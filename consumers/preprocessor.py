"""
Multi-Topic Consumer with Preprocessing
Subscribes to multiple Kafka topics and performs basic preprocessing on incoming data
"""
import json
from kafka import KafkaConsumer
from datetime import datetime
import re

# Kafka configuration
KAFKA_BROKER = 'localhost:9092'
TOPICS = ['firewall-logs', 'system-tickets', 'network-traffic']

# Initialize Kafka consumer
consumer = KafkaConsumer(
    *TOPICS,
    bootstrap_servers=[KAFKA_BROKER],
    value_deserializer=lambda m: json.loads(m.decode('utf-8')),
    auto_offset_reset='latest',
    enable_auto_commit=True,
    group_id='preprocessing-consumer-group'
)

class DataPreprocessor:
    """Preprocessing logic for different data sources"""
    
    def __init__(self):
        self.message_counts = {topic: 0 for topic in TOPICS}
        
    def preprocess_firewall_log(self, data):
        """Validate and enrich firewall logs"""
        # Validate required fields
        required_fields = ['timestamp', 'source_ip', 'dest_ip', 'action', 'protocol']
        if not all(field in data for field in required_fields):
            return None
        
        # Validate IP addresses
        ip_pattern = r'^(\d{1,3}\.){3}\d{1,3}$'
        if not (re.match(ip_pattern, data['source_ip']) and re.match(ip_pattern, data['dest_ip'])):
            return None
        
        # Add enrichment
        data['processed_at'] = datetime.now().isoformat()
        data['is_blocked'] = data['action'] in ['DENY', 'DROP']
        data['risk_score'] = 'HIGH' if data['is_blocked'] else 'LOW'
        
        return data
    
    def preprocess_system_ticket(self, data):
        """Clean and categorize system tickets"""
        # Validate required fields
        if 'description' not in data or 'severity' not in data:
            return None
        
        # Text cleaning
        description = data['description'].strip()
        if len(description) < 10:  # Too short to be meaningful
            return None
        
        # Add enrichment
        data['processed_at'] = datetime.now().isoformat()
        data['word_count'] = len(description.split())
        data['has_critical_keywords'] = any(
            keyword in description.lower() 
            for keyword in ['critical', 'crash', 'failure', 'down', 'outage']
        )
        data['priority'] = 'P1' if data['severity'] == 'CRITICAL' else (
            'P2' if data['severity'] == 'HIGH' else 'P3'
        )
        
        return data
    
    def preprocess_network_traffic(self, data):
        """Validate and analyze network traffic"""
        # Validate required fields
        required_fields = ['source_ip', 'dest_ip', 'bytes_sent', 'protocol']
        if not all(field in data for field in required_fields):
            return None
        
        # Validate numeric fields
        if data['bytes_sent'] < 0 or data.get('bytes_received', 0) < 0:
            return None
        
        # Add enrichment
        data['processed_at'] = datetime.now().isoformat()
        data['total_bytes'] = data['bytes_sent'] + data.get('bytes_received', 0)
        data['is_large_transfer'] = data['total_bytes'] > 1000000  # > 1MB
        
        # Classify traffic type by port
        common_ports = {
            80: 'HTTP', 443: 'HTTPS', 22: 'SSH', 
            25: 'SMTP', 53: 'DNS', 3306: 'MySQL',
            5432: 'PostgreSQL', 6379: 'Redis'
        }
        data['service'] = common_ports.get(data.get('dest_port'), 'UNKNOWN')
        
        return data
    
    def process_message(self, topic, message):
        """Route message to appropriate preprocessor"""
        self.message_counts[topic] += 1
        
        if topic == 'firewall-logs':
            return self.preprocess_firewall_log(message)
        elif topic == 'system-tickets':
            return self.preprocess_system_ticket(message)
        elif topic == 'network-traffic':
            return self.preprocess_network_traffic(message)
        
        return None

def main():
    """Main consumer loop"""
    print(f"Starting Multi-Topic Consumer with Preprocessing...")
    print(f"Kafka Broker: {KAFKA_BROKER}")
    print(f"Subscribed Topics: {', '.join(TOPICS)}")
    print("-" * 80)
    
    preprocessor = DataPreprocessor()
    
    try:
        for message in consumer:
            topic = message.topic
            value = message.value
            
            # Preprocess the message
            processed_data = preprocessor.process_message(topic, value)
            
            if processed_data:
                # Display processed data
                print(f"\n[{topic}] Message #{preprocessor.message_counts[topic]}")
                print(f"Original: {json.dumps(value, indent=2)[:200]}...")
                print(f"Processed: {json.dumps(processed_data, indent=2)[:200]}...")
                print("-" * 80)
                
                # Here you could:
                # - Write to a database
                # - Send to another Kafka topic
                # - Trigger alerts
                # - Store in a data lake
            else:
                print(f"[{topic}] Invalid message skipped")
    
    except KeyboardInterrupt:
        print("\n\nShutting down consumer...")
        print("\nMessage Statistics:")
        for topic, count in preprocessor.message_counts.items():
            print(f"  {topic}: {count} messages processed")
    finally:
        consumer.close()

if __name__ == "__main__":
    main()
