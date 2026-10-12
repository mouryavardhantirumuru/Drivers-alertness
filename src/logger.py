"""
Event Logger for Driver Alertness Monitoring System
Logs drowsiness events, eye closure durations, and nod triggers to CSV.
"""

import os
import csv
from datetime import datetime

class EventLogger:
    def __init__(self, log_path=None):
        if log_path is None:
            log_dir = os.path.join(os.path.dirname(__file__), "..", "results")
            os.makedirs(log_dir, exist_ok=True)
            log_path = os.path.join(log_dir, "drowsiness_log.csv")

        self.log_path = log_path
        self._init_csv()

    def _init_csv(self):
        if not os.path.exists(self.log_path):
            with open(self.log_path, mode='w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow([
                    "Timestamp",
                    "Event_Type",
                    "Eye_Closed_Duration_Sec",
                    "Head_Nods_Window",
                    "Yawn_Detected",
                    "Alertness_Score",
                    "Trigger_Reasons"
                ])

    def log_event(self, event_type, telemetry):
        """Records an incident into CSV"""
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        reasons = "; ".join(telemetry.get("drowsy_reasons", []))
        try:
            with open(self.log_path, mode='a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow([
                    now_str,
                    event_type,
                    f"{telemetry.get('eye_closed_duration', 0.0):.2f}",
                    telemetry.get('nod_count', 0),
                    "Yes" if telemetry.get('yawn_detected') else "No",
                    telemetry.get('alertness_score', 100),
                    reasons if reasons else "N/A"
                ])
        except Exception as e:
            print(f"[EventLogger] Error logging event: {e}")
