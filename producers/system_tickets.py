"""
System Tickets Producer
Generates unstructured text-based system error tickets and streams them to Kafka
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
TOPIC_NAME = 'system-tickets'

# Initialize Kafka producer
producer = KafkaProducer(
    bootstrap_servers=[KAFKA_BROKER],
    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)

# Error templates for realistic ticket generation
ERROR_TEMPLATES = [
    "Server {server} is experiencing high CPU utilization ({cpu}%). Investigation needed.",
    "Database connection timeout on {server}. Users reporting slow response times.",
    "Application crash detected on {server}: {error_msg}",
    "Memory leak suspected on {server}. Available memory: {memory}MB.",
    "Network connectivity issues between {server} and {dest_server}.",
    "Disk space critical on {server}. Only {disk}GB remaining.",
    "Authentication service failure on {server}. Multiple login attempts failing.",
    "API endpoint /{endpoint} returning 500 errors. Error rate: {error_rate}%.",
    "SSL certificate expiring in {days} days on {server}.",
    "Backup job failed on {server}. Error: {error_msg}"
]

SEVERITY_LEVELS = ['LOW', 'MEDIUM', 'HIGH', 'CRITICAL']

def generate_error_message():
    """Generate a realistic error message"""
    template = random.choice(ERROR_TEMPLATES)
    
    return template.format(
        server=f"srv-{random.choice(['web', 'db', 'api', 'cache'])}-{random.randint(1, 10):02d}",
        dest_server=f"srv-{random.choice(['web', 'db', 'api', 'cache'])}-{random.randint(1, 10):02d}",
        cpu=random.randint(85, 99),
        memory=random.randint(100, 500),
        disk=random.randint(1, 10),
        error_rate=random.randint(10, 50),
        days=random.randint(1, 30),
        endpoint=random.choice(['users', 'orders', 'products', 'checkout', 'api/v1/data']),
        error_msg=random.choice([
            'NullPointerException',
            'Connection refused',
            'Timeout exceeded',
            'Out of memory',
            'Permission denied'
        ])
    )

def generate_ticket():
    """Generate a simulated system ticket"""
    ticket = {
        'ticket_id': f"TKT-{random.randint(10000, 99999)}",
        'timestamp': datetime.now().isoformat(),
        'severity': random.choice(SEVERITY_LEVELS),
        'category': random.choice(['Infrastructure', 'Application', 'Network', 'Security', 'Database']),
        'description': generate_error_message(),
        'reported_by': fake.name(),
        'assigned_to': fake.name() if random.random() > 0.3 else None,
        'status': random.choice(['NEW', 'OPEN', 'IN_PROGRESS'])
    }
    return ticket

def main():
    """Main producer loop"""
    print(f"Starting System Tickets Producer...")
    print(f"Kafka Broker: {KAFKA_BROKER}")
    print(f"Topic: {TOPIC_NAME}")
    print("-" * 50)
    
    try:
        message_count = 0
        while True:
            # Generate and send ticket
            ticket = generate_ticket()
            
            producer.send(
                TOPIC_NAME,
                value=ticket
            )
            
            message_count += 1
            print(f"[{message_count}] {ticket['ticket_id']} | {ticket['severity']} | {ticket['description'][:60]}...")
            
            # Flush to ensure delivery
            producer.flush()
            
            # Sleep for a random interval (tickets come less frequently)
            time.sleep(random.uniform(1.0, 3.0))
            
    except KeyboardInterrupt:
        print("\nShutting down producer...")
    finally:
        producer.close()
        print(f"Total messages sent: {message_count}")

if __name__ == "__main__":
    main()
