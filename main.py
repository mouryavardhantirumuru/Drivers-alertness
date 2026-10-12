"""
Driver Alertness Monitoring System
Main Application Entry Point

Author: Computer Vision & AI Mini-Project
"""

import os
import sys
import time
import argparse
from datetime import datetime
import cv2
import numpy as np

# Ensure src modules are resolvable
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from src.detector import DriverAlertnessDetector
from src.audio_manager import AudioManager
from src.ui_overlay import UIOverlay
from src.logger import EventLogger

def parse_arguments():
    parser = argparse.ArgumentParser(description="Driver Alertness Monitoring System")
    parser.add_argument("--camera", type=int, default=0, help="Webcam device index (default: 0)")
    parser.add_argument("--eye-time", type=float, default=2.0, help="Seconds eyes closed to trigger alarm (default: 2.0)")
    parser.add_argument("--nod-thresh", type=int, default=15, help="Y-pixel threshold for head nod (default: 15)")
    parser.add_argument("--nod-max", type=int, default=3, help="Max nods in 10s window before alert (default: 3)")
    parser.add_argument("--demo", action="store_true", help="Run simulated driver video test mode (no webcam needed)")
    return parser.parse_args()

def generate_synthetic_driver_frame(step_count):
    """
    Generates a realistic synthetic test driver frame when running in test/demo mode
    or when no physical camera is plugged in.
    """
    frame = np.zeros((480, 640, 3), dtype=np.uint8)
    # Background cabin gradient
    frame[:] = (35, 30, 25)

    # Steering wheel
    cv2.circle(frame, (320, 560), 180, (60, 60, 60), 16)

    # Simulated driver face position
    # Simulate head nodding cyclically around step 150-250
    t = step_count * 0.05
    y_offset = int(25 * np.sin(t * 3)) if (100 < step_count < 220) else 0

    face_x, face_y = 220, 110 + y_offset
    face_w, face_h = 200, 240

    # Draw head
    cv2.ellipse(frame, (face_x + face_w // 2, face_y + face_h // 2),
                (face_w // 2, face_h // 2), 0, 0, 360, (190, 160, 140), -1)

    # Eyes: simulate closed eyes around step 240-360
    eyes_closed = (240 < step_count < 360)
    left_eye = (face_x + 55, face_y + 90)
    right_eye = (face_x + 145, face_y + 90)

    if not eyes_closed:
        # Open eyes (white sclera + black pupil)
        cv2.circle(frame, left_eye, 14, (255, 255, 255), -1)
        cv2.circle(frame, left_eye, 6, (40, 20, 10), -1)
        cv2.circle(frame, right_eye, 14, (255, 255, 255), -1)
        cv2.circle(frame, right_eye, 6, (40, 20, 10), -1)
    else:
        # Closed eye slits
        cv2.line(frame, (left_eye[0] - 15, left_eye[1]), (left_eye[0] + 15, left_eye[1]), (60, 40, 30), 3)
        cv2.line(frame, (right_eye[0] - 15, right_eye[1]), (right_eye[0] + 15, right_eye[1]), (60, 40, 30), 3)

    # Mouth
    cv2.ellipse(frame, (face_x + 100, face_y + 180), (30, 10), 0, 0, 360, (90, 50, 70), -1)
    return frame

def main():
    args = parse_arguments()
    print("=" * 60)
    print("   DRIVER ALERTNESS & FATIGUE MONITORING SYSTEM")
    print("=" * 60)
    print(f"Eye Closure Threshold : {args.eye_time}s")
    print(f"Head Nod Threshold    : {args.nod_thresh}px delta (>= {args.nod_max} nods in 10s)")
    print(f"Camera Device         : {args.camera}")
    print("Controls:")
    print("  [Q]  Quit Application")
    print("  [R]  Reset Monitoring Stats")
    print("  [M]  Mute / Unmute Siren Alarm")
    print("  [S]  Capture & Save Screenshot")
    print("=" * 60)

    # Initialize modules
    detector = DriverAlertnessDetector(
        eye_close_threshold=args.eye_time,
        nod_threshold_y=args.nod_thresh,
        nod_count_max=args.nod_max
    )
    audio = AudioManager()
    ui = UIOverlay()
    logger = EventLogger()

    # Camera setup
    is_demo_mode = args.demo
    cap = None
    if not is_demo_mode:
        cap = cv2.VideoCapture(args.camera)
        if not cap.isOpened():
            print(f"[Warning] Webcam index {args.camera} not accessible. Falling back to Demo Test Mode.")
            is_demo_mode = True

    fps = 0.0
    frame_count = 0
    start_time = time.time()
    last_drowsy_state = False
    step_count = 0

    screenshot_dir = os.path.join(os.path.dirname(__file__), "screenshots")
    os.makedirs(screenshot_dir, exist_ok=True)

    try:
        while True:
            loop_start = time.time()

            if is_demo_mode:
                frame = generate_synthetic_driver_frame(step_count)
                step_count += 1
                time.sleep(0.033) # ~30 FPS emulation
            else:
                success, frame = cap.read()
                if not success:
                    print("[Warning] Camera frame read dropped. Retrying...")
                    time.sleep(0.05)
                    continue
                # Mirror camera for intuitive driver self-view
                frame = cv2.flip(frame, 1)

            # Analyze frame
            telemetry = detector.process_frame(frame)

            # Handle Audio Alarm Trigger
            if telemetry["drowsy_detected"]:
                audio.play_alarm()
            else:
                audio.stop_alarm()

            # Event logging transitions
            if telemetry["drowsy_detected"] and not last_drowsy_state:
                logger.log_event("DROWSINESS_TRIGGERED", telemetry)
                last_drowsy_state = True
            elif not telemetry["drowsy_detected"] and last_drowsy_state:
                logger.log_event("ALERTNESS_RECOVERED", telemetry)
                last_drowsy_state = False

            # Draw HUD
            display_frame = ui.draw_hud(frame, telemetry, fps=fps, is_muted=audio.muted)

            # Display window
            cv2.imshow("Driver Alertness Monitoring System - AI Mini Project", display_frame)

            # Keyboard interactions
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q') or key == 27: # 'q' or ESC
                print("[System] User requested exit.")
                break
            elif key == ord('r'):
                detector.reset_stats()
                print("[System] Telemetry stats reset.")
            elif key == ord('m'):
                muted = audio.toggle_mute()
                print(f"[System] Audio mute state: {'MUTED' if muted else 'UNMUTED'}")
            elif key == ord('s'):
                snap_path = os.path.join(screenshot_dir, f"snapshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png")
                cv2.imwrite(snap_path, display_frame)
                print(f"[System] Snapshot saved to: {snap_path}")

            # Calculate FPS
            frame_count += 1
            elapsed = time.time() - start_time
            if elapsed >= 1.0:
                fps = frame_count / elapsed
                frame_count = 0
                start_time = time.time()

    except KeyboardInterrupt:
        print("\n[System] Interrupted by user.")
    finally:
        audio.stop_alarm()
        if cap and cap.isOpened():
            cap.release()
        cv2.destroyAllWindows()
        print("[System] Application shut down cleanly.")

if __name__ == "__main__":
    main()
