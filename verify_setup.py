"""
Verification Script for Kafka Streaming Setup
Checks if Kafka cluster is healthy and topics are created
"""
import time
from kafka import KafkaAdminClient, KafkaProducer, KafkaConsumer
from kafka.admin import NewTopic
from kafka.errors import KafkaError

KAFKA_BROKER = 'localhost:9092'
TOPICS = ['firewall-logs', 'system-tickets', 'network-traffic']

def check_kafka_connection():
    """Check if Kafka broker is accessible"""
    print("🔍 Checking Kafka connection...")
    try:
        admin_client = KafkaAdminClient(
            bootstrap_servers=[KAFKA_BROKER],
            request_timeout_ms=5000
        )
        print("✅ Successfully connected to Kafka broker")
        admin_client.close()
        return True
    except Exception as e:
        print(f"❌ Failed to connect to Kafka: {e}")
        print("💡 Make sure Docker containers are running: docker-compose up -d")
        return False

def list_topics():
    """List all available topics"""
    print("\n📋 Listing Kafka topics...")
    try:
        admin_client = KafkaAdminClient(bootstrap_servers=[KAFKA_BROKER])
        topics = admin_client.list_topics()
        print(f"✅ Available topics: {topics}")
        admin_client.close()
        return topics
    except Exception as e:
        print(f"❌ Failed to list topics: {e}")
        return []

def create_topics_if_needed():
    """Create topics if they don't exist"""
    print("\n🔧 Creating topics (if needed)...")
    try:
        admin_client = KafkaAdminClient(bootstrap_servers=[KAFKA_BROKER])
        existing_topics = admin_client.list_topics()
        
        topics_to_create = []
        for topic_name in TOPICS:
            if topic_name not in existing_topics:
                topics_to_create.append(
                    NewTopic(
                        name=topic_name,
                        num_partitions=3,
                        replication_factor=1
                    )
                )
                print(f"  Creating topic: {topic_name}")
        
        if topics_to_create:
            admin_client.create_topics(topics_to_create)
            print(f"✅ Created {len(topics_to_create)} topics")
        else:
            print("✅ All topics already exist")
        
        admin_client.close()
        return True
    except Exception as e:
        print(f"❌ Failed to create topics: {e}")
        return False

def test_producer():
    """Test sending a message to Kafka"""
    print("\n📤 Testing producer...")
    try:
        producer = KafkaProducer(
            bootstrap_servers=[KAFKA_BROKER],
            value_serializer=lambda v: str(v).encode('utf-8')
        )
        
        test_message = "Test message from verification script"
        future = producer.send('firewall-logs', test_message)
        result = future.get(timeout=10)
        
        print(f"✅ Successfully sent test message to partition {result.partition} at offset {result.offset}")
        producer.close()
        return True
    except Exception as e:
        print(f"❌ Failed to send message: {e}")
        return False

def test_consumer():
    """Test consuming messages from Kafka"""
    print("\n📥 Testing consumer...")
    try:
        consumer = KafkaConsumer(
            'firewall-logs',
            bootstrap_servers=[KAFKA_BROKER],
            auto_offset_reset='earliest',
            consumer_timeout_ms=5000,
            group_id='verification-test-group'
        )
        
        message_count = 0
        for message in consumer:
            message_count += 1
            print(f"  Received message from partition {message.partition} at offset {message.offset}")
            if message_count >= 3:  # Read a few messages
                break
        
        consumer.close()
        print(f"✅ Successfully consumed {message_count} message(s)")
        return True
    except Exception as e:
        print(f"❌ Failed to consume messages: {e}")
        return False

def main():
    """Run all verification checks"""
    print("=" * 60)
    print("🚀 Kafka Streaming Setup - Verification Script")
    print("=" * 60)
    
    checks = [
        ("Kafka Connection", check_kafka_connection),
        ("List Topics", list_topics),
        ("Create Topics", create_topics_if_needed),
        ("Producer Test", test_producer),
        ("Consumer Test", test_consumer)
    ]
    
    results = {}
    for check_name, check_func in checks:
        result = check_func()
        results[check_name] = result
        time.sleep(1)
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 VERIFICATION SUMMARY")
    print("=" * 60)
    
    for check_name, result in results.items():
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{check_name}: {status}")
    
    all_passed = all(results.values())
    
    if all_passed:
        print("\n🎉 All checks passed! Your Kafka setup is ready.")
        print("\n📝 Next steps:")
        print("  1. Run the consumer: python consumers/preprocessor.py")
        print("  2. Run producers in separate terminals:")
        print("     - python producers/firewall_logger.py")
        print("     - python producers/system_tickets.py")
        print("     - python producers/network_traffic.py")
    else:
        print("\n⚠️ Some checks failed. Please review the errors above.")
        print("💡 Common fixes:")
        print("  - Ensure Docker is running: docker ps")
        print("  - Start Kafka cluster: docker-compose up -d")
        print("  - Install dependencies: pip install -r requirements.txt")
    
    print("=" * 60)

if __name__ == "__main__":
    main()
