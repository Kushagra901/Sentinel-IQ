import sys
import os
import pandas as pd
from app.ml.generator import SyntheticSecurityDataGenerator
from app.ml.sequence_model import train_gru_model, ARTIFACT_PATH

def main():
    print("[+] Starting GRU Sequence Model Training Pipeline...")
    generator = SyntheticSecurityDataGenerator(num_entities=100)
    print("[+] Generating synthetic security access log dataset (5,000 events)...")
    events_df, labels_df = generator.generate_dataset(num_events=5000, attack_rate=0.04)

    print(f"[+] Dataset generated: {len(events_df)} events, ground truth label breakdown:")
    print(labels_df["ground_truth_label"].value_counts().to_dict())

    print("[+] Initiating model training...")
    metrics = train_gru_model(
        events_df=events_df,
        labels_df=labels_df,
        artifact_path=ARTIFACT_PATH,
        epochs=30,
        patience=5,
        lr=0.001
    )

    print("\n[+] Training Complete!")
    print(f"    - Epochs Trained: {metrics['epochs_trained']}")
    print(f"    - Final Train Loss: {metrics['final_train_loss']}")
    print(f"    - Final Val Loss: {metrics['final_val_loss']}")
    print(f"    - Val PR-AUC: {metrics['val_pr_auc']}")
    print(f"    - Model Weights Saved To: {metrics['artifact_path']}")

    if metrics['val_pr_auc'] > 0.30:
        print("[SUCCESS] Validation PR-AUC exceeds target threshold (> 0.30). Model ready for ensemble inference.")
    else:
        print("[WARNING] Validation PR-AUC below target threshold.")

if __name__ == "__main__":
    main()
