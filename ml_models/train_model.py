"""
ML Model Training Script
Trains Isolation Forest for anomaly detection on security logs
"""
import pandas as pd
import numpy as np
import joblib
import json
import os
from datetime import datetime
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score, precision_recall_curve
import argparse


class AnomalyDetectionModel:
    def __init__(self, contamination=0.05):
        """
        Initialize the anomaly detection model
        
        Args:
            contamination: Expected proportion of anomalies in dataset
        """
        self.contamination = contamination
        self.model = IsolationForest(
            contamination=contamination,
            random_state=42,
            n_estimators=100,
            max_samples='auto',
            n_jobs=-1
        )
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.feature_names = []
        
    def prepare_features(self, df, data_type='firewall'):
        """
        Prepare features based on data type
        
        Args:
            df: Input dataframe
            data_type: Type of data (firewall, network, tickets)
        """
        features = df.copy()
        
        if data_type == 'firewall':
            # Encode categorical features
            categorical_cols = ['action', 'protocol']
            for col in categorical_cols:
                if col in features.columns:
                    if col not in self.label_encoders:
                        self.label_encoders[col] = LabelEncoder()
                        features[col] = self.label_encoders[col].fit_transform(features[col].astype(str))
                    else:
                        features[col] = self.label_encoders[col].transform(features[col].astype(str))
            
            # Extract IP features (simple: count octets, check private ranges)
            if 'source_ip' in features.columns:
                features['src_is_private'] = features['source_ip'].apply(
                    lambda x: 1 if str(x).startswith(('10.', '172.', '192.168.')) else 0
                )
            if 'dest_ip' in features.columns:
                features['dst_is_private'] = features['dest_ip'].apply(
                    lambda x: 1 if str(x).startswith(('10.', '172.', '192.168.')) else 0
                )
            
            # Select numeric features
            numeric_features = ['source_port', 'dest_port', 'packet_size', 
                              'src_is_private', 'dst_is_private', 'action', 'protocol']
            
        elif data_type == 'network':
            # Encode categorical
            categorical_cols = ['protocol', 'flow_type']
            for col in categorical_cols:
                if col in features.columns:
                    if col not in self.label_encoders:
                        self.label_encoders[col] = LabelEncoder()
                        features[col] = self.label_encoders[col].fit_transform(features[col].astype(str))
                    else:
                        features[col] = self.label_encoders[col].transform(features[col].astype(str))
            
            # Calculate derived features
            if 'bytes_sent' in features.columns and 'bytes_received' in features.columns:
                features['bytes_ratio'] = features['bytes_sent'] / (features['bytes_received'] + 1)
            if 'packets_sent' in features.columns and 'packets_received' in features.columns:
                features['packets_ratio'] = features['packets_sent'] / (features['packets_received'] + 1)
            
            numeric_features = ['source_port', 'dest_port', 'bytes_sent', 'bytes_received',
                              'packets_sent', 'packets_received', 'duration_ms', 
                              'protocol', 'flow_type', 'bytes_ratio', 'packets_ratio']
        
        else:  # tickets
            # Encode categorical
            categorical_cols = ['severity', 'category', 'status']
            for col in categorical_cols:
                if col in features.columns:
                    if col not in self.label_encoders:
                        self.label_encoders[col] = LabelEncoder()
                        features[col] = self.label_encoders[col].fit_transform(features[col].astype(str))
                    else:
                        features[col] = self.label_encoders[col].transform(features[col].astype(str))
            
            # Text length features
            if 'description' in features.columns:
                features['desc_length'] = features['description'].str.len()
            
            numeric_features = ['severity', 'category', 'status', 'desc_length']
        
        # Filter to only existing columns
        numeric_features = [f for f in numeric_features if f in features.columns]
        self.feature_names = numeric_features
        
        return features[numeric_features]
    
    def train(self, X_train, y_train=None):
        """Train the model"""
        # Scale features
        X_scaled = self.scaler.fit_transform(X_train)
        
        # Train Isolation Forest
        self.model.fit(X_scaled)
        
        print(f"✓ Model trained on {len(X_train)} samples")
        print(f"✓ Features used: {self.feature_names}")
        
    def predict(self, X):
        """Predict anomalies (-1 for anomaly, 1 for normal)"""
        X_scaled = self.scaler.transform(X)
        predictions = self.model.predict(X_scaled)
        # Convert to binary (1 for anomaly, 0 for normal)
        return (predictions == -1).astype(int)
    
    def predict_scores(self, X):
        """Get anomaly scores (lower = more anomalous)"""
        X_scaled = self.scaler.transform(X)
        return self.model.score_samples(X_scaled)
    
    def save(self, model_dir):
        """Save model and preprocessing objects"""
        os.makedirs(model_dir, exist_ok=True)
        
        joblib.dump(self.model, os.path.join(model_dir, 'isolation_forest.pkl'))
        joblib.dump(self.scaler, os.path.join(model_dir, 'scaler.pkl'))
        joblib.dump(self.label_encoders, os.path.join(model_dir, 'label_encoders.pkl'))
        
        # Save metadata
        metadata = {
            'contamination': self.contamination,
            'feature_names': self.feature_names,
            'trained_at': datetime.now().isoformat()
        }
        with open(os.path.join(model_dir, 'metadata.json'), 'w') as f:
            json.dump(metadata, f, indent=2)
        
        print(f"✓ Model saved to {model_dir}")
    
    @classmethod
    def load(cls, model_dir):
        """Load trained model"""
        model = cls()
        model.model = joblib.load(os.path.join(model_dir, 'isolation_forest.pkl'))
        model.scaler = joblib.load(os.path.join(model_dir, 'scaler.pkl'))
        model.label_encoders = joblib.load(os.path.join(model_dir, 'label_encoders.pkl'))
        
        with open(os.path.join(model_dir, 'metadata.json'), 'r') as f:
            metadata = json.load(f)
            model.contamination = metadata['contamination']
            model.feature_names = metadata['feature_names']
        
        return model


def evaluate_model(y_true, y_pred, y_scores):
    """Evaluate model performance"""
    print("\n" + "="*60)
    print("MODEL EVALUATION RESULTS")
    print("="*60)
    
    # Check if we have both classes
    unique_classes = len(set(y_true))
    
    # Classification report
    print("\nClassification Report:")
    try:
        if unique_classes > 1:
            print(classification_report(y_true, y_pred, target_names=['Normal', 'Anomaly'], zero_division=0))
        else:
            # Only one class present
            labels = sorted(set(y_true))
            print(classification_report(y_true, y_pred, labels=labels, target_names=['Normal'] if 0 in labels else ['Anomaly'], zero_division=0))
            print("\n⚠️  WARNING: Only one class present in dataset (no anomalies or no normal samples)")
    except Exception as e:
        print(f"Classification report error: {e}")
    
    # Confusion matrix
    print("\nConfusion Matrix:")
    try:
        cm = confusion_matrix(y_true, y_pred)
        if cm.shape == (2, 2):
            print(f"                Predicted Normal  Predicted Anomaly")
            print(f"Actual Normal        {cm[0][0]:6d}           {cm[0][1]:6d}")
            print(f"Actual Anomaly       {cm[1][0]:6d}           {cm[1][1]:6d}")
            
            # Additional metrics
            tn, fp, fn, tp = cm.ravel()
        else:
            # Only one class
            print(f"Only one class present: {cm[0][0]} samples correctly classified")
            if 0 in set(y_true):
                tn, fp, fn, tp = cm[0][0], 0, 0, 0
            else:
                tn, fp, fn, tp = 0, 0, 0, cm[0][0]
        
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0
        f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
        
        print(f"\nDetailed Metrics:")
        print(f"  Precision: {precision:.4f}")
        print(f"  Recall:    {recall:.4f}")
        print(f"  F1-Score:  {f1:.4f}")
        
    except Exception as e:
        print(f"Confusion matrix error: {e}")
    
    # ROC AUC
    try:
        if unique_classes > 1:
            roc_auc = roc_auc_score(y_true, -y_scores)  # Negative because lower scores = more anomalous
            print(f"\nROC AUC Score: {roc_auc:.4f}")
        else:
            print(f"\nROC AUC Score: N/A (only one class present)")
    except Exception as e:
        print(f"\nROC AUC calculation skipped: Only one class in dataset")
    
    print("="*60 + "\n")


def main():
    parser = argparse.ArgumentParser(description="Train anomaly detection model")
    parser.add_argument("--data-type", type=str, default="firewall", 
                       choices=['firewall', 'network', 'tickets'],
                       help="Type of data to train on")
    parser.add_argument("--train-file", type=str, required=True,
                       help="Path to training data CSV")
    parser.add_argument("--test-file", type=str, default=None,
                       help="Path to test data CSV (optional)")
    parser.add_argument("--model-dir", type=str, default="ml_models/saved_models",
                       help="Directory to save trained model")
    parser.add_argument("--contamination", type=float, default=0.05,
                       help="Expected proportion of anomalies")
    
    args = parser.parse_args()
    
    print(f"\n{'='*60}")
    print(f"TRAINING ANOMALY DETECTION MODEL")
    print(f"{'='*60}")
    print(f"Data Type: {args.data_type}")
    print(f"Training File: {args.train_file}")
    print(f"Contamination: {args.contamination}")
    print(f"{'='*60}\n")
    
    # Load training data
    print("Loading training data...")
    train_df = pd.read_csv(args.train_file)
    print(f"✓ Loaded {len(train_df)} training samples")
    
    if 'label' in train_df.columns:
        y_train = train_df['label']
        print(f"  - Normal samples: {(y_train == 0).sum()}")
        print(f"  - Anomaly samples: {(y_train == 1).sum()}")
    else:
        y_train = None
        print("  - No labels found (unsupervised training)")
    
    # Initialize and train model
    print("\nInitializing model...")
    model = AnomalyDetectionModel(contamination=args.contamination)
    
    print("Preparing features...")
    X_train = model.prepare_features(train_df, data_type=args.data_type)
    
    print("Training model...")
    model.train(X_train, y_train)
    
    # Evaluate on training data
    if y_train is not None:
        print("\nEvaluating on training data...")
        train_pred = model.predict(X_train)
        train_scores = model.predict_scores(X_train)
        evaluate_model(y_train, train_pred, train_scores)
    
    # Evaluate on test data if provided
    if args.test_file:
        print(f"\nLoading test data from {args.test_file}...")
        test_df = pd.read_csv(args.test_file)
        print(f"✓ Loaded {len(test_df)} test samples")
        
        X_test = model.prepare_features(test_df, data_type=args.data_type)
        
        if 'label' in test_df.columns:
            y_test = test_df['label']
            print(f"  - Normal samples: {(y_test == 0).sum()}")
            print(f"  - Anomaly samples: {(y_test == 1).sum()}")
            
            print("\nEvaluating on test data...")
            test_pred = model.predict(X_test)
            test_scores = model.predict_scores(X_test)
            evaluate_model(y_test, test_pred, test_scores)
    
    # Save model
    print(f"\nSaving model to {args.model_dir}...")
    model_save_dir = os.path.join(args.model_dir, args.data_type)
    model.save(model_save_dir)
    
    print("\n✓ Training complete!")


if __name__ == "__main__":
    main()
