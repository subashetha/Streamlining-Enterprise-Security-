import streamlit as st
import pandas as pd
import json
import time
from kafka import KafkaConsumer
from datetime import datetime
import plotly.express as px
import plotly.graph_objects as go
from ml_models.inference import RealtimeAnomalyDetector
import threading
from collections import deque
import os

# Page Config
st.set_page_config(
    page_title="Security Intelligence Dashboard",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for "Wow" factor
st.markdown("""
<style>
    .main {
        background-color: #0e1117;
    }
    .stMetric {
        background-color: #1e2130;
        padding: 15px;
        border-radius: 10px;
        border: 1px solid #4a4a4a;
    }
    .anomaly-card {
        background-color: #3e0e0e;
        padding: 10px;
        border-radius: 5px;
        border-left: 5px solid #ff4b4b;
        margin-bottom: 10px;
    }
    .normal-card {
        background-color: #0e2e0e;
        padding: 10px;
        border-radius: 5px;
        border-left: 5px solid #4bff4b;
        margin-bottom: 10px;
    }
</style>
""", unsafe_allow_html=True)

# Configuration
KAFKA_BROKER = os.getenv('KAFKA_BROKER', 'localhost:9092')
TOPICS = ['firewall-logs', 'network-traffic', 'system-tickets']

# Initialize Session State for data storage
if 'logs' not in st.session_state:
    st.session_state.logs = deque(maxlen=100)
if 'alerts' not in st.session_state:
    st.session_state.alerts = deque(maxlen=20)
if 'stats' not in st.session_state:
    st.session_state.stats = {
        'total': 0,
        'anomalies': 0,
        'firewall_count': 0,
        'network_count': 0,
        'tickets_count': 0
    }

# Load Models
@st.cache_resource
def load_detectors():
    detectors = {}
    model_dir = 'ml_models/saved_models'
    for dtype in ['firewall', 'network', 'tickets']:
        try:
            detectors[dtype] = RealtimeAnomalyDetector(model_dir, data_type=dtype)
        except Exception as e:
            st.warning(f"Could not load {dtype} model: {e}")
            detectors[dtype] = None
    return detectors

detectors = load_detectors()

# Sidebar
st.sidebar.title("🛡️ Security Controls")
st.sidebar.markdown("---")
st.sidebar.info("Monitoring live Kafka streams from enterprise infrastructure.")

status_placeholder = st.sidebar.empty()
status_placeholder.success("Pipeline: Active")

# Dashboard Layout with Tabs for Better Navigation
st.title("🛡️ Streamlining Enterprise Security: Intelligence Dashboard")
st.markdown("---")

# Create tabs for organized navigation
tab_overview, tab_monitoring, tab_analytics, tab_settings = st.tabs(["📊 Overview", "📡 Real-Time Monitoring", "📈 Analytics", "⚙️ Settings"])

with tab_overview:
    st.header("Dashboard Overview")
    st.info("Welcome to the Security Intelligence Dashboard. Use the tabs above to navigate through different sections.")

    # Metrics Section - Responsive
    st.subheader("Key Metrics")
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        total_metric = st.metric("Total Logs", st.session_state.stats['total'])
    with col2:
        anomaly_metric = st.metric("Anomalies Detected", st.session_state.stats['anomalies'], delta=f"{(st.session_state.stats['anomalies']/(st.session_state.stats['total']+1)*100):.1f}%", delta_color="inverse")
    with col3:
        fw_metric = st.metric("Firewall Events", st.session_state.stats['firewall_count'])
    with col4:
        net_metric = st.metric("Network Flows", st.session_state.stats['network_count'])
    with col5:
        tkt_metric = st.metric("System Tickets", st.session_state.stats['tickets_count'])

    st.markdown("---")
    st.subheader("Quick Actions")
    if st.button("Start Live Monitoring Session", key="overview_start"):
        st.info("Simulation mode activated. Switch to 'Real-Time Monitoring' tab for details.")

with tab_monitoring:
    st.header("Real-Time Monitoring")

    # Main Content Area - Responsive
    left_col, right_col = st.columns([2, 1])

    with left_col:
        with st.expander("📡 Real-Time Log Stream", expanded=True):
            st.markdown("**Latest logs from your security infrastructure**")
            log_display = st.empty()

    with right_col:
        with st.expander("🚨 Critical Alerts", expanded=True):
            st.markdown("**Anomalies detected in real-time**")
            alert_display = st.empty()

# Background Thread for Kafka Consumption
def consume_kafka():
    try:
        consumer = KafkaConsumer(
            *TOPICS,
            bootstrap_servers=[KAFKA_BROKER],
            value_deserializer=lambda x: json.loads(x.decode('utf-8')),
            auto_offset_reset='latest'
        )
        
        for message in consumer:
            topic = message.topic
            data = message.value
            
            # Map topic to data type
            dtype = 'firewall' if 'firewall' in topic else 'network' if 'network' in topic else 'tickets'
            
            # Update Dashboard Stats
            st.session_state.stats['total'] += 1
            if dtype == 'firewall': st.session_state.stats['firewall_count'] += 1
            elif dtype == 'network': st.session_state.stats['network_count'] += 1
            else: st.session_state.stats['tickets_count'] += 1
            
            # ML Prediction
            prediction = {'is_anomaly': False, 'confidence': 0.0}
            if detectors.get(dtype):
                try:
                    prediction = detectors[dtype].detect(data)
                except:
                    pass
            
            # Add to logs
            log_entry = {
                'timestamp': datetime.now().strftime("%H:%M:%S"),
                'type': dtype.upper(),
                'source': data.get('source_ip', 'N/A'),
                'is_anomaly': prediction['is_anomaly'],
                'confidence': prediction.get('confidence', 0.0),
                'details': str(data)
            }
            st.session_state.logs.appendleft(log_entry)
            
            # Add to alerts if anomalous
            if prediction['is_anomaly']:
                st.session_state.stats['anomalies'] += 1
                st.session_state.alerts.appendleft(log_entry)
                
    except Exception as e:
        st.error(f"Kafka connection error: {e}")

# Note: In Streamlit, long-running threads that update session state are tricky.
# For this demo, we'll simulate the live feed by reading from the session state
# which we'll populate using a loop or a button.

st.markdown("---")
st.subheader("📈 Anomaly Distribution")

# Plotly chart placeholder
chart_col1, chart_col2 = st.columns(2)

if st.session_state.logs:
    df_logs = pd.DataFrame(list(st.session_state.logs))
    
    with chart_col1:
        fig_pie = px.pie(df_logs, names='type', title="Log Type Distribution", hole=0.4)
        st.plotly_chart(fig_pie, use_container_width=True)
        
    with chart_col2:
        if 'is_anomaly' in df_logs.columns:
            fig_bar = px.bar(df_logs.groupby(['type', 'is_anomaly']).size().reset_index(name='count'), 
                           x='type', y='count', color='is_anomaly', 
                           title="Anomalies by Category", barmode='group')
            st.plotly_chart(fig_bar, use_container_width=True)

# Start Simulation Button
if st.button("Start Live Monitoring Session"):
    st.info("Simulation mode activated. In a real environment, this connects directly to Kafka.")
    
    # Placeholder for live updates
    for i in range(20):
        # Simulate a log
        import random
        dtypes = ['firewall', 'network', 'tickets']
        dt = random.choice(dtypes)
        
        st.session_state.stats['total'] += 1
        st.session_state.stats[f'{dt}_count'] += 1
        
        is_anom = random.random() > 0.8
        if is_anom: st.session_state.stats['anomalies'] += 1
        
        entry = {
            'timestamp': datetime.now().strftime("%H:%M:%S"),
            'type': dt.upper(),
            'source': f"192.168.1.{random.randint(2, 254)}",
            'is_anomaly': is_anom,
            'details': f"Auto-generated simulation log for {dt}"
        }
        st.session_state.logs.appendleft(entry)
        if is_anom: st.session_state.alerts.appendleft(entry)
        
        # Update metrics
        total_metric.metric("Total Logs", st.session_state.stats['total'])
        anomaly_metric.metric("Anomalies Detected", st.session_state.stats['anomalies'], delta=f"{(st.session_state.stats['anomalies']/(st.session_state.stats['total']+1)*100):.1f}%", delta_color="inverse")
        fw_metric.metric("Firewall Events", st.session_state.stats['firewall_count'])
        net_metric.metric("Network Flows", st.session_state.stats['network_count'])
        tkt_metric.metric("System Tickets", st.session_state.stats['tickets_count'])
        
        # Update stream
        with log_display.container():
            for log in list(st.session_state.logs)[:10]:
                card_class = "anomaly-card" if log['is_anomaly'] else "normal-card"
                st.markdown(f"""
                <div class="{card_class}">
                    <b>[{log['timestamp']}] {log['type']} Log</b> | Source: {log['source']}<br/>
                    Status: {'🚨 ANOMALOUS' if log['is_anomaly'] else '✅ Normal'}
                </div>
                """, unsafe_allow_html=True)
                
        # Update alerts
        with alert_display.container():
            for alert in list(st.session_state.alerts)[:5]:
                st.markdown(f"""
                <div class="anomaly-card">
                    <b>{alert['timestamp']}</b>: Critical anomaly in {alert['type']}<br/>
                    Target: {alert['source']}
                </div>
                """, unsafe_allow_html=True)
                
        time.sleep(0.5)
        st.rerun()

st.sidebar.markdown("---")
st.sidebar.write("Developed for CSE Hackathon 🚀")
