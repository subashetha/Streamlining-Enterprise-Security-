"""
Network Traffic Producer
Generates network flow data and streams them to Kafka
"""
import json
import time
import random
from datetime import datetime
from kafka import KafkaProducer
from faker import Faker

fake = Faker()

# Kafka configuration
KAFKA_BROKER = 'localhost:9092'
TOPIC_NAME = 'network-traffic'

# Initialize Kafka producer
producer = KafkaProducer(
    bootstrap_servers=[KAFKA_BROKER],
    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)

def generate_network_flow():
    """Generate a simulated network flow entry"""
    protocols = ['TCP', 'UDP', 'ICMP']
    flow_types = ['INBOUND', 'OUTBOUND', 'INTERNAL']
    
    # Simulate different traffic patterns
    is_bulk_transfer = random.random() > 0.7
    bytes_transferred = random.randint(100000, 10000000) if is_bulk_transfer else random.randint(64, 50000)
    
    flow = {
        'timestamp': datetime.now().isoformat(),
        'flow_id': f"flow-{random.randint(100000, 999999)}",
        'source_ip': fake.ipv4(),
        'dest_ip': fake.ipv4(),
        'source_port': random.randint(1024, 65535),
        'dest_port': random.choice([80, 443, 22, 25, 53, 3306, 5432, 6379, 8080, 9200]),
        'protocol': random.choice(protocols),
        'flow_type': random.choice(flow_types),
        'bytes_sent': bytes_transferred,
        'bytes_received': random.randint(64, bytes_transferred // 2) if bytes_transferred > 1000 else random.randint(64, 1000),
        'packets_sent': random.randint(1, 1000),
        'packets_received': random.randint(1, 1000),
        'duration_ms': random.randint(10, 5000),
        'flags': random.choice(['SYN', 'ACK', 'FIN', 'PSH', 'RST', 'SYN-ACK'])
    }
    return flow

def main():
    """Main producer loop"""
    print(f"Starting Network Traffic Producer...")
    print(f"Kafka Broker: {KAFKA_BROKER}")
    print(f"Topic: {TOPIC_NAME}")
    print("-" * 50)
    
    try:
        message_count = 0
        while True:
            # Generate and send flow
            flow = generate_network_flow()
            
            producer.send(
                TOPIC_NAME,
                value=flow
            )
            
            message_count += 1
            bytes_mb = flow['bytes_sent'] / 1024 / 1024
            print(f"[{message_count}] {flow['flow_type']} | {flow['source_ip']}:{flow['source_port']} -> "
                  f"{flow['dest_ip']}:{flow['dest_port']} | {bytes_mb:.2f}MB | {flow['protocol']}")
            
            # Flush to ensure delivery
            producer.flush()
            
            # Sleep for a random interval (network flows are frequent)
            time.sleep(random.uniform(0.3, 1.5))
            
    except KeyboardInterrupt:
        print("\nShutting down producer...")
    finally:
        producer.close()
        print(f"Total messages sent: {message_count}")

if __name__ == "__main__":
    main()
