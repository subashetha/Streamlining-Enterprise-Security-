"""
Real-Time Inference Module
Loads trained model and performs real-time anomaly detection
"""
import joblib
import json
import os
from ml_models.train_model import AnomalyDetectionModel


class RealtimeAnomalyDetector:
    def __init__(self, model_dir, data_type='firewall'):
        """
        Initialize real-time detector
        
        Args:
            model_dir: Directory containing trained model
            data_type: Type of data (firewall, network, tickets)
        """
        self.data_type = data_type
        model_path = os.path.join(model_dir, data_type)
        
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model not found at {model_path}")
        
        print(f"Loading {data_type} model from {model_path}...")
        self.model = AnomalyDetectionModel.load(model_path)
        print(f"✓ Model loaded successfully")
        print(f"  Features: {self.model.feature_names}")
    
    def detect(self, data_dict):
        """
        Detect anomaly in a single data point
        
        Args:
            data_dict: Dictionary containing data fields
            
        Returns:
            dict: {
                'is_anomaly': bool,
                'anomaly_score': float,
                'confidence': float
            }
        """
        import pandas as pd
        
        # Convert to DataFrame
        df = pd.DataFrame([data_dict])
        
        # Prepare features
        X = self.model.prepare_features(df, data_type=self.data_type)
        
        # Predict
        prediction = self.model.predict(X)[0]
        score = self.model.predict_scores(X)[0]
        
        # Calculate confidence (normalized score)
        # Lower scores are more anomalous
        confidence = abs(score) / 0.5  # Normalize roughly
        confidence = min(max(confidence, 0), 1)  # Clamp to [0, 1]
        
        return {
            'is_anomaly': bool(prediction),
            'anomaly_score': float(score),
            'confidence': float(confidence)
        }
    
    def detect_batch(self, data_list):
        """
        Detect anomalies in a batch of data
        
        Args:
            data_list: List of dictionaries
            
        Returns:
            list: List of detection results
        """
        import pandas as pd
        
        df = pd.DataFrame(data_list)
        X = self.model.prepare_features(df, data_type=self.data_type)
        
        predictions = self.model.predict(X)
        scores = self.model.predict_scores(X)
        
        results = []
        for pred, score in zip(predictions, scores):
            confidence = abs(score) / 0.5
            confidence = min(max(confidence, 0), 1)
            
            results.append({
                'is_anomaly': bool(pred),
                'anomaly_score': float(score),
                'confidence': float(confidence)
            })
        
        return results


# Example usage
if __name__ == "__main__":
    # Test with sample data
    detector = RealtimeAnomalyDetector('ml_models/saved_models', data_type='firewall')
    
    # Test normal traffic
    normal_log = {
        'source_ip': '192.168.1.50',
        'dest_ip': '8.8.8.8',
        'action': 'ALLOW',
        'protocol': 'TCP',
        'source_port': 54321,
        'dest_port': 443,
        'packet_size': 1200
    }
    
    result = detector.detect(normal_log)
    print(f"\nNormal Log Result:")
    print(f"  Is Anomaly: {result['is_anomaly']}")
    print(f"  Score: {result['anomaly_score']:.4f}")
    print(f"  Confidence: {result['confidence']:.4f}")
    
    # Test suspicious traffic
    suspicious_log = {
        'source_ip': '192.168.1.100',
        'dest_ip': '10.0.0.5',
        'action': 'DENY',
        'protocol': 'TCP',
        'source_port': 12345,
        'dest_port': 22,
        'packet_size': 64
    }
    
    result = detector.detect(suspicious_log)
    print(f"\nSuspicious Log Result:")
    print(f"  Is Anomaly: {result['is_anomaly']}")
    print(f"  Score: {result['anomaly_score']:.4f}")
    print(f"  Confidence: {result['confidence']:.4f}")
