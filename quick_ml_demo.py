"""
Quick ML Demo Script
Generates small dataset and trains a single model for demonstration
"""
import os
import sys

print("="*60)
print("ML MODEL TRAINING DEMO")
print("="*60)

# Step 1: Generate small dataset
print("\n[1/4] Generating sample dataset...")
os.system("python dataset_generation\\generate_dataset.py --duration 0.01 --output-dir data\\raw --items-per-second 10")

# Step 2: Split data
print("\n[2/4] Splitting data...")
os.system("python dataset_generation\\split_data.py --input-dir data\\raw --output-dir data\\processed")

# Step 3: Train firewall model
print("\n[3/4] Training firewall anomaly detection model...")
os.system("python ml_models\\train_model.py --data-type firewall --train-file data\\processed\\firewall_logs_train.csv --test-file data\\processed\\firewall_logs_test.csv --model-dir ml_models\\saved_models")

# Step 4: Test inference
print("\n[4/4] Testing model inference...")
os.system("python test_ml_inference.py")

print("\n" + "="*60)
print("DEMO COMPLETE!")
print("="*60)
