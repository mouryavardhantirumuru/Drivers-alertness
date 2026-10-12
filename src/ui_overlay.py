"""
UI Overlay Renderer for Driver Alertness Monitoring System
Renders high-tech HUD, gauges, telemetry cards, bounding boxes, and alert banners.
"""

import cv2
import time
import numpy as np

class UIOverlay:
    def __init__(self):
        # Color definitions (BGR format)
        self.COLOR_BG_PANEL = (20, 24, 33)       # Dark slate
        self.COLOR_GREEN = (46, 204, 113)        # Alert safe
        self.COLOR_AMBER = (0, 165, 255)         # Warning orange/amber
        self.COLOR_RED = (40, 40, 235)           # Critical alert red
        self.COLOR_CYAN = (240, 200, 0)          # Cyber cyan
        self.COLOR_WHITE = (245, 245, 245)
        self.COLOR_GRAY = (140, 140, 140)

        self.flash_state = False
        self.last_flash_time = time.time()

    def draw_hud(self, frame, telemetry, fps=0.0, is_muted=False):
        """Draws the complete HUD overlay on top of the camera frame"""
        h, w, _ = frame.shape
        curr_time = time.time()

        # Update flashing flag every 0.3s
        if curr_time - self.last_flash_time > 0.28:
            self.flash_state = not self.flash_state
            self.last_flash_time = curr_time

        # 1. Bounding Boxes for Face and Eyes
        if telemetry["face_box"]:
            fx, fy, fw, fh = telemetry["face_box"]
            box_color = self.COLOR_CYAN
            if telemetry["status_level"] == "CRITICAL":
                box_color = self.COLOR_RED
            elif telemetry["status_level"] == "WARNING":
                box_color = self.COLOR_AMBER

            # Draw rounded corners / tech brackets
            cv2.rectangle(frame, (fx, fy), (fx + fw, fy + fh), box_color, 2)
            cv2.putText(frame, "DRIVER FACE", (fx + 5, fy - 8),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, box_color, 1)

            # Draw Eyes
            for (ex, ey, ew, eh) in telemetry["eyes"]:
                cv2.rectangle(frame, (ex, ey), (ex + ew, ey + eh), (0, 255, 255), 2)
                cv2.circle(frame, (ex + ew // 2, ey + eh // 2), 2, (0, 255, 255), -1)

        # 2. Critical Warning Flashing Border
        if telemetry["status_level"] == "CRITICAL" and self.flash_state:
            border_thickness = 12
            cv2.rectangle(frame, (0, 0), (w, h), self.COLOR_RED, border_thickness)

        # 3. Top Header Bar
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (w, 55), self.COLOR_BG_PANEL, -1)
        cv2.addWeighted(overlay, 0.75, frame, 0.25, 0, frame)

        cv2.putText(frame, "DRIVER ALERTNESS & FATIGUE MONITOR", (20, 35),
                    cv2.FONT_HERSHEY_DUPLEX, 0.75, self.COLOR_WHITE, 2)

        # FPS indicator
        cv2.putText(frame, f"FPS: {fps:.1f}", (w - 130, 35),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, self.COLOR_CYAN, 2)

        # 4. Telemetry Glassmorphism Card (Left Side)
        card_w, card_h = 320, 210
        card_x, card_y = 20, 70
        overlay = frame.copy()
        cv2.rectangle(overlay, (card_x, card_y), (card_x + card_w, card_y + card_h), self.COLOR_BG_PANEL, -1)
        cv2.addWeighted(overlay, 0.72, frame, 0.28, 0, frame)
        cv2.rectangle(frame, (card_x, card_y), (card_x + card_w, card_y + card_h), (60, 70, 90), 1)

        # Card Title
        cv2.putText(frame, "TELEMETRY DASHBOARD", (card_x + 15, card_y + 25),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, self.COLOR_CYAN, 1)

        # --- A. Alertness Score Bar ---
        score = telemetry["alertness_score"]
        score_color = self.COLOR_GREEN if score >= 70 else (self.COLOR_AMBER if score >= 45 else self.COLOR_RED)
        cv2.putText(frame, f"Alertness: {score}%", (card_x + 15, card_y + 55),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.52, self.COLOR_WHITE, 1)

        # Bar background and fill
        bar_x, bar_y, bar_w, bar_h = card_x + 140, card_y + 44, 155, 12
        cv2.rectangle(frame, (bar_x, bar_y), (bar_x + bar_w, bar_y + bar_h), (50, 50, 60), -1)
        fill_w = int(bar_w * (score / 100.0))
        if fill_w > 0:
            cv2.rectangle(frame, (bar_x, bar_y), (bar_x + fill_w, bar_y + bar_h), score_color, -1)

        # --- B. Eye Closure Duration Bar ---
        eye_dur = telemetry["eye_closed_duration"]
        eye_ratio = telemetry["eye_closed_ratio"]
        eye_color = self.COLOR_GREEN if eye_dur < 0.8 else (self.COLOR_AMBER if eye_dur < 2.0 else self.COLOR_RED)
        eye_text = f"Eye Closed: {eye_dur:.1f}s" if telemetry["eyes_closed"] else "Eyes: OPEN"
        cv2.putText(frame, eye_text, (card_x + 15, card_y + 90),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.52, self.COLOR_WHITE, 1)

        bar_y2 = card_y + 79
        cv2.rectangle(frame, (bar_x, bar_y2), (bar_x + bar_w, bar_y2 + bar_h), (50, 50, 60), -1)
        fill_w2 = int(bar_w * eye_ratio)
        if fill_w2 > 0:
            cv2.rectangle(frame, (bar_x, bar_y2), (bar_x + fill_w2, bar_y2 + bar_h), eye_color, -1)

        # --- C. Head Nods Counter ---
        nod_count = telemetry["nod_count"]
        nod_color = self.COLOR_GREEN if nod_count == 0 else (self.COLOR_AMBER if nod_count < 3 else self.COLOR_RED)
        cv2.putText(frame, f"Head Nods (10s): {nod_count}/3", (card_x + 15, card_y + 125),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.52, nod_color, 1)

        # --- D. Yawn Status ---
        yawn_str = "ACTIVE" if telemetry["yawn_detected"] else "Normal"
        yawn_color = self.COLOR_AMBER if telemetry["yawn_detected"] else self.COLOR_GRAY
        cv2.putText(frame, f"Yawn / Mouth: {yawn_str}", (card_x + 15, card_y + 155),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.52, yawn_color, 1)

        # --- E. Audio Alarm Status ---
        audio_text = "MUTED [M]" if is_muted else ("ALARM ON" if telemetry["drowsy_detected"] else "STANDBY")
        audio_color = (150, 150, 150) if is_muted else (self.COLOR_RED if telemetry["drowsy_detected"] else self.COLOR_GREEN)
        cv2.putText(frame, f"Siren Audio: {audio_text}", (card_x + 15, card_y + 188),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.52, audio_color, 1)

        # 5. Status Banner (Bottom-Center)
        status_lvl = telemetry["status_level"]
        banner_color = self.COLOR_GREEN if status_lvl == "ALERT" else (self.COLOR_AMBER if status_lvl == "WARNING" else self.COLOR_RED)

        banner_w, banner_h = min(w - 40, 720), 45
        banner_x = (w - banner_w) // 2
        banner_y = h - 90

        overlay = frame.copy()
        cv2.rectangle(overlay, (banner_x, banner_y), (banner_x + banner_w, banner_y + banner_h), (25, 25, 35), -1)
        cv2.addWeighted(overlay, 0.8, frame, 0.2, 0, frame)
        cv2.rectangle(frame, (banner_x, banner_y), (banner_x + banner_w, banner_y + banner_h), banner_color, 2)

        status_text = telemetry["status_text"]
        cv2.putText(frame, status_text, (banner_x + 18, banner_y + 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.65, banner_color, 2)

        # 6. Bottom Controls Helper Bar
        cv2.putText(frame, "[Q] Quit    [R] Reset Stats    [M] Toggle Audio Mute    [S] Save Snapshot",
                    (20, h - 18), cv2.FONT_HERSHEY_SIMPLEX, 0.48, self.COLOR_GRAY, 1)

        return frame
