# 🛡️ Streamlining Enterprise Security: Real-Time Intelligence & Anomaly Detection

[![Python 3.11](https://img.shields.io/badge/python-3.11-blue.svg)](https://www.python.org/downloads/release/python-3110/)
[![Kafka](https://img.shields.io/badge/Streaming-Apache%20Kafka-black.svg)](https://kafka.apache.org/)
[![Scikit-Learn](https://img.shields.io/badge/ML-Scikit--Learn-orange.svg)](https://scikit-learn.org/)
[![NLP](https://img.shields.io/badge/NLP-spaCy-green.svg)](https://spacy.io/)
[![Docker](https://img.shields.io/badge/Container-Docker-blue.svg)](https://www.docker.com/)

> A production-grade, distributed pipeline for real-time security log ingestion, NLP-based ticket parsing, and unsupervised machine learning anomaly detection.

---

## 🚀 Vision
In modern enterprise environments, security teams are buried under millions of logs daily. This project solves the "log fatigue" problem by automating the detection of "the unknown"—identifying suspicious activities the moment they hit the stream using advanced statistical baselines and Machine Learning.

## ✨ Key Features

- **⚡ Real-Time Ingestion**: Distributed log streaming using **Apache Kafka** cluster.
- **🧠 Intelligence Layer**: 
    - **NLP Module**: Uses **spaCy** to parse unstructured system tickets and extract critical entities (IPs, Error Codes, Hostnames).
    - **ML Anomaly Detection**: Unsupervised **Isolation Forest** models that learn "normal" behavior and flag outliers.
- **📊 3-Channel Monitoring**:
    - **Firewall Logs**: Detecting port scans and unauthorized access attempts.
    - **Network Flows**: Identifying data exfiltration patterns via byte/packet ratios.
    - **System Tickets**: Flagging critical security incidents from text descriptions.
- **📈 Observability**: Real-time drift detection and statistical monitoring (Z-score analysis).
- **🐳 DevOps Ready**: Fully containerized with Docker and versioned with DVC.

---

## 🏗️ System Architecture

```mermaid
graph TD
    subgraph "Data Sources (Producers)"
        P1[Firewall Logger]
        P2[Network Traffic Sim]
        P3[System Ticket Gen]
    end

    subgraph "Distributed Messaging"
        K[Apache Kafka Cluster]
    end

    subgraph "Processing Layer (Consumers)"
        ETL[ETL Pipeline]
        NLP[spaCy ENT Parser]
        ML[Anomaly Detection Models]
    end

    subgraph "Output & Alerts"
        MON[Monitor & stats]
        ALT[Critical Alerts]
        DVC[DVC Data Store]
    end

    P1 & P2 & P3 --> K
    K --> ETL
    ETL --> NLP
    NLP --> ML
    ML --> MON
    MON --> ALT
    ML --> DVC
```

---

## 🛠️ Tech Stack

| Component | Technology |
| :--- | :--- |
| **Streaming** | Apache Kafka, Zookeeper |
| **Machine Learning** | Scikit-Learn (Isolation Forest), Joblib, NumPy |
| **NLP** | spaCy (en_core_web_sm) |
| **Data Processing** | Pandas, Pydantic (Validation) |
| **Simulation** | Faker, Custom Python Producers |
| **DevOps & Data** | Docker, Docker Compose, DVC |

---

## 🚦 Quick Start

### 1. Prerequisites
Ensure you have Python 3.11 and Docker installed.

### 2. Setup Environment
```bash
# Install dependencies
pip install -r requirements.txt

# Download NLP model
python -m spacy download en_core_web_sm
```

### 3. Bootstrap ML Models
Run the quick demo to generate a sample dataset and train the initial models:
```bash
python quick_ml_demo.py
```

### 4. Deploy Streaming Cluster
```bash
docker-compose up -d
```

### 5. Launch Real-Time Pipeline
Open separate terminals for each:
```bash
# Start Stream Monitors
python consumers/monitor.py

# Start Producers
python producers/firewall_logger.py
python producers/network_traffic.py
python producers/system_tickets.py
```

### 6. Start Visual Dashboard (Killer Demo Feature)
```bash
streamlit run dashboard.py
```
This will open a professional dashbord in your browser to visualize live streams and ML anomalies.


---

## 🧠 Machine Learning Details

### Isolation Forest Algorithm
We use Isolation Forest for its ability to detect anomalies in high-dimensional data without requiring labeled "attack" data. It works by "isolating" observations—anomalies are easier to isolate and thus have shorter path lengths in the forest.

**Features Engineered:**
- **Network**: `bytes_ratio`, `packets_ratio`, `duration_ms`.
- **Firewall**: `src_is_private`, `dst_is_private`, `port_reputation`.
- **Tickets**: `severity_score`, `desc_complexity`.

---

## 📂 Project Structure
```text
├── ml_models/              # ML training and inference engine
├── etl_pipeline/           # Core transformation logic
├── producers/              # Kafka log simulators
├── consumers/              # Real-time processing workers
├── dataset_generation/     # Synthetic data factory
├── data/raw/               # Raw log storage
├── data/processed/         # Feature-engineered splits
├── docker-compose.yml      # Infrastructure as Code
└── dvc.yaml               # Data Version Control Pipeline
```

---

## 🏆 Hackathon Context
This project was developed to demonstrate how modern Cloud-Native technologies can be combined with AI to create a self-healing, intelligent security posture for enterprises. It handles the full data lifecycle: **Ingestion → Transformation → Intelligence → Alerting.**

---

Created with ❤️ for the CSE Hackathon.
