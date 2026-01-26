from typing import List, Dict, Any
from .config import config

class AnomalyDetector:
    def __init__(self):
        self.rules = [
            self._check_private_ips,
            self._check_off_hours,
            self._check_high_port_usage
        ]

    def _check_private_ips(self, ticket: Dict[str, Any]) -> float:
        """
        Heuristic: Private IPs in external ticket context might be anomalous 
        (depending on specific logic, here just counting them as score modifier)
        """
        score = 0.0
        ips = ticket.get("ips", [])
        for ip in ips:
            if ip.startswith("192.168.") or ip.startswith("10."):
                score += 0.5
        return score

    def _check_off_hours(self, ticket: Dict[str, Any]) -> float:
        """
        Heuristic: Activity during off-hours (e.g., 10 PM - 6 AM)
        """
        # This assumes 'timestamps' or 'timestamp_processed' is available and parsed
        # For simplicity, we check processing time if no event time found
        timestamp_str = ticket.get("timestamp_processed")
        if timestamp_str:
            try:
                # Basic ISO format check
                from datetime import datetime
                dt = datetime.fromisoformat(timestamp_str)
                hour = dt.hour
                if config.OFF_HOURS_START <= hour or hour <= config.OFF_HOURS_END:
                    return 0.8
            except ValueError:
                pass
        return 0.0

    def _check_high_port_usage(self, ticket: Dict[str, Any]) -> float:
        """
        Heuristic: Usage of non-standard high ports might be suspicious
        """
        score = 0.0
        ports = ticket.get("ports", [])
        for port in ports:
            try:
                p = int(port)
                if p > 1024 and p != 8080 and p != 443: # Example exclusion
                    score += 0.3
            except ValueError:
                pass
        return score

    def detect_anomalies(self, tickets: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        for ticket in tickets:
            anomaly_score = 0.0
            flags = []
            
            for rule in self.rules:
                score = rule(ticket)
                if score > 0:
                    anomaly_score += score
                    flags.append(rule.__name__)
            
            ticket["anomaly_score"] = anomaly_score
            ticket["anomaly_flags"] = flags
            ticket["is_anomaly"] = anomaly_score > 1.0 # Threshold
            
        return tickets
