"""
Firewall Log Producer
Generates structured firewall logs and streams them to Kafka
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
TOPIC_NAME = 'firewall-logs'

# Initialize Kafka producer
producer = KafkaProducer(
    bootstrap_servers=[KAFKA_BROKER],
    value_serializer=lambda v: json.dumps(v).encode('utf-8'),
    key_serializer=lambda k: k.encode('utf-8') if k else None
)

def generate_firewall_log():
    """Generate a simulated firewall log entry"""
    actions = ['ALLOW', 'DENY', 'DROP']
    protocols = ['TCP', 'UDP', 'ICMP', 'HTTP', 'HTTPS']
    
    log = {
        'timestamp': datetime.now().isoformat(),
        'source_ip': fake.ipv4(),
        'dest_ip': fake.ipv4(),
        'action': random.choice(actions),
        'protocol': random.choice(protocols),
        'source_port': random.randint(1024, 65535),
        'dest_port': random.choice([80, 443, 22, 3306, 5432, 8080]),
        'packet_size': random.randint(64, 1500)
    }
    return log

def main():
    """Main producer loop"""
    print(f"Starting Firewall Log Producer...")
    print(f"Kafka Broker: {KAFKA_BROKER}")
    print(f"Topic: {TOPIC_NAME}")
    print("-" * 50)
    
    try:
        message_count = 0
        while True:
            # Generate and send log
            log = generate_firewall_log()
            
            # Use source_ip as key for partitioning
            producer.send(
                TOPIC_NAME,
                key=log['source_ip'],
                value=log
            )
            
            message_count += 1
            print(f"[{message_count}] Sent: {log['action']} | {log['source_ip']} -> {log['dest_ip']} | {log['protocol']}")
            
            # Flush to ensure delivery
            producer.flush()
            
            # Sleep for a random interval (simulate real-time logs)
            time.sleep(random.uniform(0.5, 2.0))
            
    except KeyboardInterrupt:
        print("\nShutting down producer...")
    finally:
        producer.close()
        print(f"Total messages sent: {message_count}")

if __name__ == "__main__":
    main()
