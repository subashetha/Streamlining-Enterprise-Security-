"""
Pipeline Monitor & Alerting System
Consumes messages from all topics to monitor health and data quality.
"""
import json
import time
import statistics
from collections import deque
from kafka import KafkaConsumer
from datetime import datetime
import threading

# Configuration
KAFKA_BROKER = 'localhost:9092'
TOPICS = ['firewall-logs', 'network-traffic', 'system-tickets']

# Monitoring Configuration
WINDOW_SIZE = 100  # Number of samples for drift detection
ALERT_THRESHOLD_STD_DEV = 3.0  # Z-score threshold for drift

class PipelineMonitor:
    def __init__(self):
        self.consumer = KafkaConsumer(
            *TOPICS,
            bootstrap_servers=[KAFKA_BROKER],
            value_deserializer=lambda x: json.loads(x.decode('utf-8')),
            auto_offset_reset='latest',
            group_id='pipeline-monitor-group'
        )
        
        # Metrics storage
        self.metrics = {
            'firewall-logs': {'count': 0, 'last_seen': None, 'packet_sizes': deque(maxlen=WINDOW_SIZE)},
            'network-traffic': {'count': 0, 'last_seen': None, 'bytes_sent': deque(maxlen=WINDOW_SIZE)},
            'system-tickets': {'count': 0, 'last_seen': None, 'severities': deque(maxlen=WINDOW_SIZE)}
        }
        
        self.baselines = {
            'packet_sizes': {'mean': 0, 'stdev': 0, 'established': False},
            'bytes_sent': {'mean': 0, 'stdev': 0, 'established': False}
        }
        
        self.running = True

    def detect_drift(self, topic, value, metric_name, value_extractor):
        """Generic drift detection using Z-score"""
        metric_val = value_extractor(value)
        if metric_val is None:
            return

        # Store value
        self.metrics[topic][metric_name].append(metric_val)
        
        # Establish baseline if we have enough initial data and haven't yet
        dq = self.metrics[topic][metric_name]
        baseline = self.baselines.get(metric_name)
        
        if not baseline['established'] and len(dq) == WINDOW_SIZE:
            baseline['mean'] = statistics.mean(dq)
            baseline['stdev'] = statistics.stdev(dq)
            baseline['established'] = True
            print(f"[INIT] Baseline established for {topic}/{metric_name}: Mean={baseline['mean']:.2f}, StdDev={baseline['stdev']:.2f}")
            return

        # Check for drift if baseline exists
        if baseline['established']:
            z_score = 0
            if baseline['stdev'] > 0:
                z_score = abs(metric_val - baseline['mean']) / baseline['stdev']
            
            if z_score > ALERT_THRESHOLD_STD_DEV:
                self.trigger_alert(
                    f"DATA DRIFT DETECTED in {topic}",
                    f"Value {metric_val} is {z_score:.2f} standard deviations from mean ({baseline['mean']:.2f})"
                )

    def trigger_alert(self, title, message):
        """Simulate an alert dispatch"""
        print(f"\n{'!'*50}")
        print(f"[ALERT] {title}")
        print(f"Details: {message}")
        print(f"Timestamp: {datetime.now().isoformat()}")
        print(f"{'!'*50}\n")

    def process_messages(self):
        print(f"Starting Pipeline Monitor on {TOPICS}...")
        try:
            for message in self.consumer:
                if not self.running:
                    break
                
                topic = message.topic
                data = message.value
                self.metrics[topic]['count'] += 1
                self.metrics[topic]['last_seen'] = datetime.now()

                # Specific monitoring logic per topic
                if topic == 'firewall-logs':
                    self.detect_drift(
                        topic, data, 'packet_sizes',
                        lambda d: d.get('packet_size')
                    )
                
                elif topic == 'network-traffic':
                    self.detect_drift(
                        topic, data, 'bytes_sent',
                        lambda d: d.get('bytes_sent')
                    )
                
                elif topic == 'system-tickets':
                    # For categorical data like severity, we closely monitor High/Critical
                    if data.get('severity') in ['HIGH', 'CRITICAL']:
                        print(f"[WARNING] High severity ticket detected: {data.get('ticket_id')}")

        except Exception as e:
            print(f"Consumer Error: {e}")
        finally:
            self.consumer.close()

    def print_stats_loop(self):
        """Periodically print health stats"""
        while self.running:
            time.sleep(10)
            print(f"\n--- Pipeline Health Report ({datetime.now().strftime('%H:%M:%S')}) ---")
            for topic, stats in self.metrics.items():
                last_seen_str = "Never"
                if stats['last_seen']:
                    seconds_ago = (datetime.now() - stats['last_seen']).total_seconds()
                    last_seen_str = f"{seconds_ago:.1f}s ago"
                    
                    # Alert on silence
                    if seconds_ago > 30:
                        self.trigger_alert(f"PIPELINE STALLED: {topic}", f"No data received for {seconds_ago:.1f} seconds")

                print(f"Topic: {topic:<20} | Count: {stats['count']:<6} | Last Active: {last_seen_str}")
            print("-" * 60)

    def start(self):
        monitor_thread = threading.Thread(target=self.process_messages)
        stats_thread = threading.Thread(target=self.print_stats_loop)
        
        monitor_thread.start()
        stats_thread.start()
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("Stopping monitor...")
            self.running = False
            monitor_thread.join()
            stats_thread.join()

if __name__ == "__main__":
    monitor = PipelineMonitor()
    monitor.start()
