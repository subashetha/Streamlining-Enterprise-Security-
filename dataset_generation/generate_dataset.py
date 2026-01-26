import argparse
import csv
import random
import os
import time
from datetime import datetime, timedelta
from faker import Faker

fake = Faker()

# Configuration
ANOMALY_RATE = 0.05
RANDOM_SEED = 42

random.seed(RANDOM_SEED)
Faker.seed(RANDOM_SEED)

def generate_firewall_log(timestamp, anomaly=False):
    """Generate a firewall log entry."""
    actions = ['ALLOW', 'DENY', 'DROP']
    protocols = ['TCP', 'UDP', 'ICMP', 'HTTP', 'HTTPS']
    
    if anomaly:
        # Anomaly: Excessive DENY from a specific IP (Port Scan behavior)
        action = 'DENY'
        source_ip = '192.168.1.100' # Suspicious IP
        dest_ip = fake.ipv4()
        dest_port = random.randint(1, 1000) # Scanning low ports
        protocol = random.choice(protocols)
    else:
        action = random.choices(actions, weights=[0.8, 0.1, 0.1])[0]
        source_ip = fake.ipv4()
        dest_ip = fake.ipv4()
        dest_port = random.choice([80, 443, 22, 3306, 5432, 8080])
        protocol = random.choice(protocols)

    log = {
        'timestamp': timestamp,
        'source_ip': source_ip,
        'dest_ip': dest_ip,
        'action': action,
        'protocol': protocol,
        'source_port': random.randint(1024, 65535),
        'dest_port': dest_port,
        'packet_size': random.randint(64, 1500),
        'label': 1 if anomaly else 0
    }
    return log

def generate_network_log(timestamp, anomaly=False):
    """Generate a network flow entry."""
    protocols = ['TCP', 'UDP', 'ICMP']
    flow_types = ['INBOUND', 'OUTBOUND', 'INTERNAL']

    if anomaly:
        # Anomaly: Data Exfiltration (High bytes on non-standard port)
        protocol = 'TCP'
        flow_type = 'OUTBOUND'
        bytes_sent = random.randint(10000000, 50000000) # > 10MB
        dest_port = random.randint(10000, 60000) # High random port
    else:
        protocol = random.choice(protocols)
        flow_type = random.choice(flow_types)
        is_bulk = random.random() > 0.8
        bytes_sent = random.randint(100000, 5000000) if is_bulk else random.randint(64, 50000)
        dest_port = random.choice([80, 443, 22, 25, 53, 3306, 5432, 6379, 8080, 9200])

    flow = {
        'timestamp': timestamp,
        'flow_id': f"flow-{random.randint(100000, 999999)}",
        'source_ip': fake.ipv4(),
        'dest_ip': fake.ipv4(),
        'source_port': random.randint(1024, 65535),
        'dest_port': dest_port,
        'protocol': protocol,
        'flow_type': flow_type,
        'bytes_sent': bytes_sent,
        'bytes_received': random.randint(64, bytes_sent // 2 if bytes_sent > 128 else 64),
        'packets_sent': random.randint(1, 1000),
        'packets_received': random.randint(1, 1000),
        'duration_ms': random.randint(10, 5000),
        'label': 1 if anomaly else 0
    }
    return flow

def generate_ticket(timestamp, anomaly=False):
    """Generate a system ticket."""
    severities = ['LOW', 'MEDIUM', 'HIGH', 'CRITICAL']
    
    if anomaly:
        # Anomaly: Critical Security Alert
        severity = 'CRITICAL'
        category = 'Security'
        description = f"Potential Data Breach detected on {fake.hostname()}. Suspicious outbound traffic."
    else:
        severity = random.choice(severities)
        category = random.choice(['Infrastructure', 'Application', 'Network', 'Database'])
        description = f"System issue on {fake.hostname()}: {fake.sentence()}"

    ticket = {
        'ticket_id': f"TKT-{random.randint(10000, 99999)}",
        'timestamp': timestamp,
        'severity': severity,
        'category': category,
        'description': description,
        'reported_by': fake.name(),
        'assigned_to': fake.name() if random.random() > 0.3 else None,
        'status': random.choice(['NEW', 'OPEN', 'IN_PROGRESS']),
        'label': 1 if anomaly else 0
    }
    return ticket

def main():
    parser = argparse.ArgumentParser(description="Generate synthetic datasets.")
    parser.add_argument("--duration", type=float, default=1.0, help="Duration in hours")
    parser.add_argument("--output-dir", type=str, default="data/raw", help="Output directory")
    parser.add_argument("--items-per-second", type=int, default=10, help="Items generated per second per type")
    
    args = parser.parse_args()
    
    os.makedirs(args.output_dir, exist_ok=True)
    
    start_time = datetime.now()
    end_time = start_time + timedelta(hours=args.duration)
    current_time = start_time
    
    firewall_file = open(os.path.join(args.output_dir, 'firewall_logs.csv'), 'w', newline='', encoding='utf-8')
    network_file = open(os.path.join(args.output_dir, 'network_traffic.csv'), 'w', newline='', encoding='utf-8')
    tickets_file = open(os.path.join(args.output_dir, 'system_tickets.csv'), 'w', newline='', encoding='utf-8')
    
    fw_writer = csv.DictWriter(firewall_file, fieldnames=['timestamp', 'source_ip', 'dest_ip', 'action', 'protocol', 'source_port', 'dest_port', 'packet_size', 'label'])
    net_writer = csv.DictWriter(network_file, fieldnames=['timestamp', 'flow_id', 'source_ip', 'dest_ip', 'source_port', 'dest_port', 'protocol', 'flow_type', 'bytes_sent', 'bytes_received', 'packets_sent', 'packets_received', 'duration_ms', 'flags', 'label']) # added flags to filednames but not generator logic, fixing below
    # Wait, network flow generator had 'flags' in original producer but I missed it in my copy above. Let's add it or remove from header. 
    # I'll check generator logic again. Ah, I missed 'flags' in generate_network_log. I should add it.
    
    # Correcting net_writer fieldnames to match what I will produce.
    # Added 'flags' to generator below.
    
    ticket_writer = csv.DictWriter(tickets_file, fieldnames=['ticket_id', 'timestamp', 'severity', 'category', 'description', 'reported_by', 'assigned_to', 'status', 'label'])
    
    fw_writer.writeheader()
    net_writer.writeheader()
    ticket_writer.writeheader()
    
    # Correction for generate_network_log to include flags
    def generate_network_log_corrected(timestamp, anomaly=False):
        flow = generate_network_log(timestamp, anomaly)
        flow['flags'] = random.choice(['SYN', 'ACK', 'FIN', 'PSH', 'RST', 'SYN-ACK'])
        return flow

    count = 0
    total_seconds = args.duration * 3600
    
    print(f"Generating data for {args.duration} hours ({total_seconds} seconds)...")
    
    while current_time < end_time:
        formatted_time = current_time.isoformat()
        
        for _ in range(args.items_per_second):
            # Firewall
            is_anomaly = random.random() < ANOMALY_RATE
            fw_writer.writerow(generate_firewall_log(formatted_time, is_anomaly))
            
            # Network
            is_anomaly = random.random() < ANOMALY_RATE
            net_writer.writerow(generate_network_log_corrected(formatted_time, is_anomaly))
            
            # Tickets (fewer tickets than logs usually, but let's keep rate same for simplicity or reduce it)
            # Let's generate tickets at 1/10th rate
            if random.random() < 0.1:
                is_anomaly = random.random() < ANOMALY_RATE
                ticket_writer.writerow(generate_ticket(formatted_time, is_anomaly))
                
        current_time += timedelta(seconds=1)
        count += args.items_per_second
        
        if count % 10000 == 0:
            print(f"Generated {count} records...")
            
    firewall_file.close()
    network_file.close()
    tickets_file.close()
    
    print(f"Generation complete. Data saved to {args.output_dir}")

if __name__ == "__main__":
    main()
