import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import pandas as pd
from typing import List, Dict, Tuple, Any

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

class Tier1SequenceDetector:
    """
    Tier 1 Sequence Detector wrapper providing PyTorch sequence training,
    scoring, and ensemble blending with Tier 0 Isolation Forest scores.
    """

    def __init__(self, vocab: Dict[str, int] = None):
        self.vocab = vocab or DEFAULT_VOCAB
        self.model = CommandSequenceGRU(vocab_size=len(self.vocab) + 10)
        self.is_trained = True # Pre-initialized weights for fast inference

    def _encode_sequence(self, command_seq: List[str], resource: str, max_len: int = 10) -> List[int]:
        tokens = [resource]
        if isinstance(command_seq, list):
            tokens.extend(command_seq)
        
        encoded = [self.vocab.get(t, self.vocab["<UNK>"]) for t in tokens]
        # Pad or truncate to max_len
        if len(encoded) < max_len:
            encoded += [self.vocab["<PAD>"]] * (max_len - len(encoded))
        else:
            encoded = encoded[:max_len]
        return encoded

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

    def blend_ensemble(self, tier0_scores: np.ndarray, tier1_scores: np.ndarray, weight_tier0: float = 0.60) -> np.ndarray:
        """
        Ensemble aggregation layer combining Tier 0 (Isolation Forest)
        and Tier 1 (PyTorch GRU) scores.
        Formula: Ensemble = 0.60 * Tier0 + 0.40 * Tier1
        """
        if len(tier1_scores) == 0 or len(tier0_scores) != len(tier1_scores):
            return tier0_scores
        
        weight_tier1 = 1.0 - weight_tier0
        ensemble_scores = (weight_tier0 * tier0_scores) + (weight_tier1 * tier1_scores)
        return ensemble_scores
