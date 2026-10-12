"""
Generates visual demonstration screenshots for documentation and presentation.
"""

import os
import cv2
import numpy as np
from src.detector import DriverAlertnessDetector
from src.ui_overlay import UIOverlay

def create_face_canvas(eye_open=True, nod_offset=0, mouth_open=False):
    canvas = np.zeros((480, 640, 3), dtype=np.uint8)
    # Interior cockpit background
    canvas[:] = (32, 28, 24)

    # Road / windshield preview at upper top
    cv2.rectangle(canvas, (0, 0), (640, 180), (45, 40, 35), -1)
    cv2.line(canvas, (320, 180), (320, 0), (120, 120, 120), 2)

    # Steering wheel
    cv2.circle(canvas, (320, 560), 200, (55, 55, 55), 20)
    cv2.circle(canvas, (320, 560), 195, (80, 80, 80), 2)

    # Driver head
    fx, fy, fw, fh = 220, 120 + nod_offset, 200, 240
    # Head contour
    cv2.ellipse(canvas, (fx + fw // 2, fy + fh // 2), (fw // 2, fh // 2), 0, 0, 360, (190, 160, 140), -1)
    cv2.ellipse(canvas, (fx + fw // 2, fy + fh // 2), (fw // 2, fh // 2), 0, 0, 360, (140, 110, 90), 2)

    # Eyes
    left_eye_center = (fx + 58, fy + 88)
    right_eye_center = (fx + 142, fy + 88)

    if eye_open:
        cv2.circle(canvas, left_eye_center, 15, (245, 245, 245), -1)
        cv2.circle(canvas, left_eye_center, 7, (45, 30, 20), -1)
        cv2.circle(canvas, right_eye_center, 15, (245, 245, 245), -1)
        cv2.circle(canvas, right_eye_center, 7, (45, 30, 20), -1)
    else:
        cv2.line(canvas, (left_eye_center[0] - 16, left_eye_center[1]),
                 (left_eye_center[0] + 16, left_eye_center[1]), (50, 35, 25), 3)
        cv2.line(canvas, (right_eye_center[0] - 16, right_eye_center[1]),
                 (right_eye_center[0] + 16, right_eye_center[1]), (50, 35, 25), 3)

    # Mouth
    if mouth_open:
        cv2.ellipse(canvas, (fx + 100, fy + 185), (28, 20), 0, 0, 360, (30, 20, 25), -1)
    else:
        cv2.line(canvas, (fx + 75, fy + 185), (fx + 125, fy + 185), (100, 60, 60), 3)

    return canvas, (fx, fy, fw, fh)

def main():
    ui = UIOverlay()
    out_dir = os.path.join(os.path.dirname(__file__), "screenshots")
    os.makedirs(out_dir, exist_ok=True)

    # 1. Alert State Snapshot
    frame1, face_box = create_face_canvas(eye_open=True, nod_offset=0)
    fx, fy, fw, fh = face_box
    telemetry_alert = {
        "face_detected": True,
        "face_box": face_box,
        "eyes": [(fx + 45, fy + 75, 26, 26), (fx + 129, fy + 75, 26, 26)],
        "eyes_closed": False,
        "eye_closed_duration": 0.0,
        "eye_closed_ratio": 0.0,
        "nod_count": 0,
        "yawn_detected": False,
        "yawn_duration": 0.0,
        "drowsy_detected": False,
        "drowsy_reasons": [],
        "alertness_score": 100,
        "status_text": "DRIVER STATUS: ALERT & SAFE",
        "status_level": "ALERT"
    }
    snap1 = ui.draw_hud(frame1, telemetry_alert, fps=29.8, is_muted=False)
    cv2.imwrite(os.path.join(out_dir, "hud_alert_state.png"), snap1)

    # 2. Warning State Snapshot (Early Nodding / Fatigue)
    frame2, face_box2 = create_face_canvas(eye_open=True, nod_offset=12)
    fx, fy, fw, fh = face_box2
    telemetry_warning = {
        "face_detected": True,
        "face_box": face_box2,
        "eyes": [(fx + 45, fy + 75, 26, 26), (fx + 129, fy + 75, 26, 26)],
        "eyes_closed": False,
        "eye_closed_duration": 0.0,
        "eye_closed_ratio": 0.0,
        "nod_count": 2,
        "yawn_detected": True,
        "yawn_duration": 1.2,
        "drowsy_detected": False,
        "drowsy_reasons": [],
        "alertness_score": 65,
        "status_text": "WARNING: Signs of fatigue (2 Nods in 10s)",
        "status_level": "WARNING"
    }
    snap2 = ui.draw_hud(frame2, telemetry_warning, fps=29.2, is_muted=False)
    cv2.imwrite(os.path.join(out_dir, "hud_warning_nodding.png"), snap2)

    # 3. Critical Drowsiness Alert Snapshot (Eyes closed > 2.0s)
    frame3, face_box3 = create_face_canvas(eye_open=False, nod_offset=20)
    ui.flash_state = True
    telemetry_critical = {
        "face_detected": True,
        "face_box": face_box3,
        "eyes": [],
        "eyes_closed": True,
        "eye_closed_duration": 2.4,
        "eye_closed_ratio": 1.0,
        "nod_count": 3,
        "yawn_detected": False,
        "yawn_duration": 0.0,
        "drowsy_detected": True,
        "drowsy_reasons": ["Eyes Closed (2.4s)", "Frequent Nodding (3x in 10s)"],
        "alertness_score": 15,
        "status_text": "CRITICAL: Eyes Closed (2.4s) & Frequent Nodding (3x)",
        "status_level": "CRITICAL"
    }
    snap3 = ui.draw_hud(frame3, telemetry_critical, fps=28.5, is_muted=False)
    cv2.imwrite(os.path.join(out_dir, "hud_critical_drowsy.png"), snap3)

    print("Demo HUD screenshots successfully generated in:", out_dir)

if __name__ == "__main__":
    main()
