import sys
from etl_pipeline.pipeline import ETLPipeline

def run_verification():
    print("Running verification script...")
    
    # 1. Load sample data
    try:
        with open("c:/CSE hackathon/example_data/sample_tickets.txt", "r") as f:
            raw_data = f.readlines()
        raw_data = [line.strip() for line in raw_data if line.strip()]
        print(f"Loaded {len(raw_data)} sample tickets.")
    except FileNotFoundError:
        print("Error: Sample data file not found.")
        return

    # 2. Run Pipeline
    pipeline = ETLPipeline()
    try:
        df, report = pipeline.run(raw_data)
        
        # 3. Verify Output
        print("\n--- Verification Results ---")
        print(f"Total processed: {report.total_records}")
        print(f"Valid records: {report.valid_records}")
        print(f"Invalid records: {report.invalid_records}")
        
        if not df.empty:
            print("\nPreview of Processed Data:")
            print(df[["ticket_id", "ips", "ports", "anomaly_score", "is_anomaly"]].to_string())
            
            # Simple assertions (optional)
            if df["is_anomaly"].sum() > 0:
                print("\n[SUCCESS] Anomaly detection is working (anomalies found).")
            else:
                print("\n[WARNING] No anomalies detected (check thresholds if this is unexpected).")
                
            if "ip_count" in df.columns:
                 print("[SUCCESS] Feature engineering is working (features generated).")
        else:
             print("[ERROR] Result dataframe is empty.")

    except Exception as e:
        print(f"[FATAL ERROR] Pipeline failed: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    run_verification()
