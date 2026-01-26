import pandas as pd
from typing import List, Dict, Any

class FeatureEngineer:
    def generate_features(self, tickets: List[Dict[str, Any]]) -> pd.DataFrame:
        df = pd.DataFrame(tickets)
        
        if df.empty:
            return df

        # Time-based features
        if "timestamp_processed" in df.columns:
            df["timestamp_dt"] = pd.to_datetime(df["timestamp_processed"])
            df["hour_of_day"] = df["timestamp_dt"].dt.hour
            df["day_of_week"] = df["timestamp_dt"].dt.dayofweek
            df["is_weekend"] = df["day_of_week"].apply(lambda x: 1 if x >= 5 else 0)

        # Entity count features
        df["ip_count"] = df["ips"].apply(lambda x: len(x) if isinstance(x, list) else 0)
        df["port_count"] = df["ports"].apply(lambda x: len(x) if isinstance(x, list) else 0)
        df["error_code_count"] = df["error_codes"].apply(lambda x: len(x) if isinstance(x, list) else 0)

        # Sequence/Text length features
        df["text_length"] = df["raw_text"].apply(lambda x: len(str(x)))
        
        # Categorical Encoding (Example: Anomaly Flags)
        # Flattening list of flags into string for simple encoding or count
        df["anomaly_flag_count"] = df["anomaly_flags"].apply(lambda x: len(x) if isinstance(x, list) else 0)

        return df
