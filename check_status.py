
import sys
import subprocess

def main():
    with open("c:/CSE hackathon/status_report.txt", "w") as f:
        f.write("--- Status Check ---\n")
        
        # Check Kafka Python
        try:
            import kafka
            f.write("[OK] kafka-python is installed.\n")
        except ImportError:
            f.write("[FAIL] kafka-python is NOT installed.\n")
            
        # Check Docker
        try:
            output = subprocess.getoutput("docker ps")
            f.write(f"\n--- Docker PS Output ---\n{output}\n")
            if "kafka" in output and "zookeeper" in output:
                f.write("\n[OK] Kafka and Zookeeper containers seem to be running.\n")
            else:
                f.write("\n[FAIL] Kafka/Zookeeper not found in docker ps.\n")
        except Exception as e:
            f.write(f"\n[ERROR] Failed to run docker ps: {e}\n")

if __name__ == "__main__":
    main()
