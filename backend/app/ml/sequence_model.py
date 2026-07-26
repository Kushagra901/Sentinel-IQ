import os
import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import pandas as pd
from typing import List, Dict, Tuple, Any
from sklearn.model_selection import train_test_split
from sklearn.metrics import precision_recall_curve, auc, average_precision_score
import mlflow
from app.config import settings

# Default artifact directory and filepath
ARTIFACT_DIR = os.path.join(os.path.dirname(__file__), "artifacts")
ARTIFACT_PATH = os.path.join(ARTIFACT_DIR, "gru_weights.pt")

# Vocabulary mapping for commands and resources
DEFAULT_VOCAB = {
    "<PAD>": 0,
    "<UNK>": 1,
    "/api/v1/auth/login": 2,
    "/api/v1/user/profile": 3,
    "/dashboard": 4,
    "/reports/monthly": 5,
    "/documents/shared": 6,
    "/api/v1/notifications": 7,
    "/admin/config": 8,
    "/db/backup/export": 9,
    "/api/v1/payroll/all": 10,
    "/security/audit_logs": 11,
    "/keys/master_vault": 12,
    "sudo su": 13,
    "cat /etc/shadow": 14,
    "nc -e /bin/sh": 15,
    "dump_credentials": 16,
    "scp -r /db/exports/": 17
}

class CommandSequenceGRU(nn.Module):
    """
    Tier 1 PyTorch GRU Network for evaluating sequential anomaly probabilities
    over entity command histories and resource access transitions.
    """
    def __init__(self, vocab_size: int, embed_dim: int = 32, hidden_dim: int = 64, num_layers: int = 1):
        super(CommandSequenceGRU, self).__init__()
        self.embedding = nn.Embedding(vocab_size, embed_dim, padding_idx=0)
        self.gru = nn.GRU(embed_dim, hidden_dim, num_layers=num_layers, batch_first=True)
        self.fc = nn.Linear(hidden_dim, 1)
        self.sigmoid = nn.Sigmoid()

    def forward(self, x):
        embedded = self.embedding(x)
        out, h_n = self.gru(embedded)
        # Take hidden state of final step
        final_state = h_n[-1]
        logits = self.fc(final_state)
        probs = self.sigmoid(logits)
        return probs

def encode_sequence_tokens(command_seq: List[str], resource: str, vocab: Dict[str, int], max_len: int = 10) -> List[int]:
    tokens = [resource]
    if isinstance(command_seq, list):
        tokens.extend(command_seq)
    
    encoded = [vocab.get(t, vocab.get("<UNK>", 1)) for t in tokens]
    if len(encoded) < max_len:
        encoded += [vocab.get("<PAD>", 0)] * (max_len - len(encoded))
    else:
        encoded = encoded[:max_len]
    return encoded

def train_gru_model(
    events_df: pd.DataFrame,
    labels_df: pd.DataFrame,
    artifact_path: str = ARTIFACT_PATH,
    epochs: int = 30,
    patience: int = 5,
    lr: float = 0.001,
    batch_size: int = 64
) -> Dict[str, Any]:
    """
    Supervised training routine for CommandSequenceGRU.
    Uses ground_truth_label, BCE loss, Adam optimizer, 80/20 train/val split, and early stopping.
    Logs parameters and metrics to MLflow and persists trained weights to disk.
    """
    if events_df.empty or labels_df.empty:
        raise ValueError("Training requires non-empty events_df and labels_df")

    # Merge events and labels on log_id
    merged_df = events_df.merge(labels_df[["log_id", "ground_truth_label"]], on="log_id", how="inner")
    if merged_df.empty:
        raise ValueError("No matching log_ids between events_df and labels_df")

    vocab = DEFAULT_VOCAB
    sequences = []
    targets = []

    for _, row in merged_df.iterrows():
        cmds = row.get("command_sequence", [])
        res = row.get("resource_accessed", "")
        seq_ids = encode_sequence_tokens(cmds, res, vocab)
        sequences.append(seq_ids)

        label_str = str(row.get("ground_truth_label", "normal")).lower()
        targets.append(1.0 if label_str == "anomaly" else 0.0)

    X = np.array(sequences, dtype=np.int64)
    y = np.array(targets, dtype=np.float32)

    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y if len(np.unique(y)) > 1 else None
    )

    train_x_tensor = torch.tensor(X_train, dtype=torch.long)
    train_y_tensor = torch.tensor(y_train, dtype=torch.float32).unsqueeze(1)
    val_x_tensor = torch.tensor(X_val, dtype=torch.long)
    val_y_tensor = torch.tensor(y_val, dtype=torch.float32).unsqueeze(1)

    train_dataset = torch.utils.data.TensorDataset(train_x_tensor, train_y_tensor)
    train_loader = torch.utils.data.DataLoader(train_dataset, batch_size=batch_size, shuffle=True)

    model = CommandSequenceGRU(vocab_size=len(vocab) + 10)
    criterion = nn.BCELoss()
    optimizer = optim.Adam(model.parameters(), lr=lr)

    best_val_loss = float("inf")
    patience_counter = 0
    best_model_state = None
    final_train_loss = 0.0
    final_val_loss = 0.0

    for epoch in range(1, epochs + 1):
        model.train()
        running_loss = 0.0
        train_batches = 0
        for batch_x, batch_y in train_loader:
            optimizer.zero_grad()
            outputs = model(batch_x)
            loss = criterion(outputs, batch_y)
            loss.backward()
            optimizer.step()
            running_loss += loss.item()
            train_batches += 1

        epoch_train_loss = running_loss / max(1, train_batches)

        # Validation phase
        model.eval()
        with torch.no_grad():
            val_outputs = model(val_x_tensor)
            val_loss = criterion(val_outputs, val_y_tensor).item()

        if val_loss < best_val_loss:
            best_val_loss = val_loss
            patience_counter = 0
            best_model_state = model.state_dict().copy()
        else:
            patience_counter += 1

        final_train_loss = epoch_train_loss
        final_val_loss = val_loss

        if patience_counter >= patience:
            print(f"[GRU Training] Early stopping triggered at epoch {epoch}")
            break

    # Restore best weights
    if best_model_state is not None:
        model.load_state_dict(best_model_state)

    # Compute validation PR-AUC
    model.eval()
    with torch.no_grad():
        val_probs = model(val_x_tensor).numpy().flatten()

    val_pr_auc = float(average_precision_score(y_val, val_probs)) if len(np.unique(y_val)) > 1 else 0.5

    # Persist model weights
    os.makedirs(os.path.dirname(artifact_path), exist_ok=True)
    torch.save(model.state_dict(), artifact_path)
    print(f"[GRU Training] Saved model weights to {artifact_path}")

    # MLflow logging
    try:
        tracking_uri = getattr(settings, "MLFLOW_TRACKING_URI", "http://localhost:5000")
        mlflow.set_tracking_uri(tracking_uri)
        mlflow.set_experiment("Tier1_GRU_Sequence_Detector")
        with mlflow.start_run(run_name="gru_training_run"):
            mlflow.log_params({
                "epochs": epochs,
                "patience": patience,
                "learning_rate": lr,
                "batch_size": batch_size,
                "embed_dim": 32,
                "hidden_dim": 64,
                "train_samples": len(X_train),
                "val_samples": len(X_val)
            })
            mlflow.log_metrics({
                "train_loss": final_train_loss,
                "val_loss": final_val_loss,
                "best_val_loss": best_val_loss,
                "val_pr_auc": val_pr_auc
            })
    except Exception as e:
        print(f"[GRU Training] MLflow logging warning: {e}")

    return {
        "status": "success",
        "epochs_trained": epoch,
        "final_train_loss": round(final_train_loss, 4),
        "final_val_loss": round(final_val_loss, 4),
        "val_pr_auc": round(val_pr_auc, 4),
        "artifact_path": artifact_path
    }

class Tier1SequenceDetector:
    """
    Tier 1 Sequence Detector wrapper providing PyTorch sequence training,
    scoring, and ensemble blending with Tier 0 Isolation Forest scores.
    """

    def __init__(self, vocab: Dict[str, int] = None, artifact_path: str = ARTIFACT_PATH):
        self.vocab = vocab or DEFAULT_VOCAB
        self.artifact_path = artifact_path
        self.model = CommandSequenceGRU(vocab_size=len(self.vocab) + 10)
        self.is_trained = False

        if os.path.exists(self.artifact_path):
            try:
                state_dict = torch.load(self.artifact_path, weights_only=True)
                self.model.load_state_dict(state_dict)
                self.is_trained = True
            except Exception as e:
                print(f"[Tier1SequenceDetector] Failed to load weights from {self.artifact_path}: {e}")
                self.is_trained = False
        else:
            self.is_trained = False

    def _encode_sequence(self, command_seq: List[str], resource: str, max_len: int = 10) -> List[int]:
        return encode_sequence_tokens(command_seq, resource, self.vocab, max_len=max_len)

    def predict_sequence_scores(self, events_df: pd.DataFrame) -> np.ndarray:
        """Evaluate sequence anomaly probabilities using PyTorch GRU."""
        if events_df.empty:
            return np.array([])

        sequences = []
        for _, row in events_df.iterrows():
            cmds = row.get("command_sequence", [])
            res = row.get("resource_accessed", "")
            seq_ids = self._encode_sequence(cmds, res)
            sequences.append(seq_ids)

        x_tensor = torch.tensor(sequences, dtype=torch.long)
        self.model.eval()
        with torch.no_grad():
            probs = self.model(x_tensor).numpy().flatten()

        # Scale GRU output probability to [0, 100]
        sequence_risk_scores = probs * 100.0
        return sequence_risk_scores

    def blend_ensemble(self, tier0_scores: np.ndarray, tier1_scores: np.ndarray, weight_tier0: float = None) -> np.ndarray:
        """
        Ensemble aggregation layer combining Tier 0 (Isolation Forest)
        and Tier 1 (PyTorch GRU) scores.
        Configurable via weight_tier0 or ENSEMBLE_TIER0_WEIGHT env var (default 0.50).
        """
        if len(tier1_scores) == 0 or len(tier0_scores) != len(tier1_scores):
            return tier0_scores

        if weight_tier0 is None:
            env_val = os.getenv("ENSEMBLE_TIER0_WEIGHT")
            if env_val is not None:
                try:
                    weight_tier0 = float(env_val)
                except ValueError:
                    weight_tier0 = 0.50
            else:
                weight_tier0 = 0.50
        
        weight_tier1 = 1.0 - weight_tier0
        ensemble_scores = (weight_tier0 * tier0_scores) + (weight_tier1 * tier1_scores)
        return ensemble_scores
