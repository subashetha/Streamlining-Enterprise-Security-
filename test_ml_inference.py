"""
Test ML Inference
Quick script to test trained models with sample data
"""
from ml_models.inference import RealtimeAnomalyDetector
import json


def test_firewall_model():
    print("\n" + "="*60)
    print("TESTING FIREWALL LOG MODEL")
    print("="*60)
    
    try:
        detector = RealtimeAnomalyDetector('ml_models/saved_models', data_type='firewall')
        
        # Test cases
        test_cases = [
            {
                'name': 'Normal HTTPS Traffic',
                'data': {
                    'source_ip': '192.168.1.50',
                    'dest_ip': '8.8.8.8',
                    'action': 'ALLOW',
                    'protocol': 'TCP',
                    'source_port': 54321,
                    'dest_port': 443,
                    'packet_size': 1200
                }
            },
            {
                'name': 'Suspicious Port Scan',
                'data': {
                    'source_ip': '192.168.1.100',
                    'dest_ip': '10.0.0.5',
                    'action': 'DENY',
                    'protocol': 'TCP',
                    'source_port': 12345,
                    'dest_port': 22,
                    'packet_size': 64
                }
            },
            {
                'name': 'Normal DNS Query',
                'data': {
                    'source_ip': '10.0.0.100',
                    'dest_ip': '8.8.4.4',
                    'action': 'ALLOW',
                    'protocol': 'UDP',
                    'source_port': 52341,
                    'dest_port': 53,
                    'packet_size': 512
                }
            }
        ]
        
        for test in test_cases:
            result = detector.detect(test['data'])
            print(f"\n{test['name']}:")
            print(f"  Is Anomaly: {'🚨 YES' if result['is_anomaly'] else '✓ NO'}")
            print(f"  Anomaly Score: {result['anomaly_score']:.4f}")
            print(f"  Confidence: {result['confidence']:.2%}")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        print("Make sure models are trained first!")


def test_network_model():
    print("\n" + "="*60)
    print("TESTING NETWORK TRAFFIC MODEL")
    print("="*60)
    
    try:
        detector = RealtimeAnomalyDetector('ml_models/saved_models', data_type='network')
        
        test_cases = [
            {
                'name': 'Normal Web Traffic',
                'data': {
                    'source_ip': '192.168.1.10',
                    'dest_ip': '93.184.216.34',
                    'source_port': 54321,
                    'dest_port': 80,
                    'protocol': 'TCP',
                    'flow_type': 'OUTBOUND',
                    'bytes_sent': 5000,
                    'bytes_received': 50000,
                    'packets_sent': 10,
                    'packets_received': 50,
                    'duration_ms': 1500
                }
            },
            {
                'name': 'Potential Data Exfiltration',
                'data': {
                    'source_ip': '10.0.0.50',
                    'dest_ip': '185.220.101.1',
                    'source_port': 45678,
                    'dest_port': 55555,
                    'protocol': 'TCP',
                    'flow_type': 'OUTBOUND',
                    'bytes_sent': 25000000,
                    'bytes_received': 1000,
                    'packets_sent': 5000,
                    'packets_received': 10,
                    'duration_ms': 30000
                }
            }
        ]
        
        for test in test_cases:
            result = detector.detect(test['data'])
            print(f"\n{test['name']}:")
            print(f"  Is Anomaly: {'🚨 YES' if result['is_anomaly'] else '✓ NO'}")
            print(f"  Anomaly Score: {result['anomaly_score']:.4f}")
            print(f"  Confidence: {result['confidence']:.2%}")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        print("Make sure models are trained first!")


def test_tickets_model():
    print("\n" + "="*60)
    print("TESTING SYSTEM TICKETS MODEL")
    print("="*60)
    
    try:
        detector = RealtimeAnomalyDetector('ml_models/saved_models', data_type='tickets')
        
        test_cases = [
            {
                'name': 'Normal Infrastructure Ticket',
                'data': {
                    'severity': 'MEDIUM',
                    'category': 'Infrastructure',
                    'status': 'OPEN',
                    'description': 'Server disk usage at 75% on web-server-01'
                }
            },
            {
                'name': 'Critical Security Alert',
                'data': {
                    'severity': 'CRITICAL',
                    'category': 'Security',
                    'status': 'NEW',
                    'description': 'Potential Data Breach detected on db-server-prod. Suspicious outbound traffic to unknown IP addresses.'
                }
            }
        ]
        
        for test in test_cases:
            result = detector.detect(test['data'])
            print(f"\n{test['name']}:")
            print(f"  Is Anomaly: {'🚨 YES' if result['is_anomaly'] else '✓ NO'}")
            print(f"  Anomaly Score: {result['anomaly_score']:.4f}")
            print(f"  Confidence: {result['confidence']:.2%}")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        print("Make sure models are trained first!")


if __name__ == "__main__":
    print("\n" + "="*60)
    print("ML MODEL INFERENCE TESTING")
    print("="*60)
    
    test_firewall_model()
    test_network_model()
    test_tickets_model()
    
    print("\n" + "="*60)
    print("TESTING COMPLETE")
    print("="*60 + "\n")
