"""
Core Detection Engine for Driver Alertness Monitoring
Performs Face Detection, Eye State Analysis, Head Nod Tracking, and Fatigue Scoring.
"""

import cv2
import time
import numpy as np

class DriverAlertnessDetector:
    def __init__(self,
                 eye_close_threshold=2.0,
                 nod_threshold_y=15,
                 nod_window_time=10.0,
                 nod_count_max=3,
                 yawn_time_threshold=2.5):
        
        # Thresholds & Parameters
        self.eye_close_threshold = eye_close_threshold
        self.nod_threshold_y = nod_threshold_y
        self.nod_window_time = nod_window_time
        self.nod_count_max = nod_count_max
        self.yawn_time_threshold = yawn_time_threshold

        # Load Haar Cascade Classifiers
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        self.eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye_tree_eyeglasses.xml')
        self.eye_alt_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')

        # State Variables
        self.eye_closed_start_time = None
        self.last_face_y = None
        self.nod_timestamps = []
        self.last_nod_detected_time = 0
        self.yawn_start_time = None
        self.total_drowsy_events = 0
        self.in_drowsy_event = False

    def reset_stats(self):
        """Resets all runtime accumulated statistics"""
        self.eye_closed_start_time = None
        self.nod_timestamps.clear()
        self.last_face_y = None
        self.yawn_start_time = None
        self.in_drowsy_event = False

    def process_frame(self, frame):
        """
        Analyzes a single video frame.
        Returns telemetry dict containing detection states, boxes, and fatigue scores.
        """
        h, w, _ = frame.shape
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        current_time = time.time()

        # Telemetry container
        telemetry = {
            "face_detected": False,
            "face_box": None,
            "eyes": [],
            "eyes_closed": False,
            "eye_closed_duration": 0.0,
            "eye_closed_ratio": 0.0, # 0.0 to 1.0 (towards threshold)
            "nod_count": 0,
            "yawn_detected": False,
            "yawn_duration": 0.0,
            "drowsy_detected": False,
            "drowsy_reasons": [],
            "alertness_score": 100,
            "status_text": "Status: Alert",
            "status_level": "ALERT" # "ALERT", "WARNING", "CRITICAL"
        }

        # Multi-scale face detection
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.25,
            minNeighbors=5,
            minSize=(90, 90)
        )

        if len(faces) > 0:
            # Focus on the most prominent / closest face (largest area)
            face = max(faces, key=lambda b: b[2] * b[3])
            fx, fy, fw, fh = face
            telemetry["face_detected"] = True
            telemetry["face_box"] = (fx, fy, fw, fh)

            face_center_y = fy + (fh // 2)

            # --- 1. HEAD NOD DETECTION ---
            if self.last_face_y is not None:
                delta_y = face_center_y - self.last_face_y
                # Sudden downward drop + debounce cooldown (0.4s)
                if delta_y > self.nod_threshold_y and (current_time - self.last_nod_detected_time > 0.4):
                    self.nod_timestamps.append(current_time)
                    self.last_nod_detected_time = current_time

            # Update tracked center coordinate with light smoothing
            self.last_face_y = face_center_y

            # --- 2. EYE STATE DETECTION ---
            # Search eyes within the upper 60% of the face ROI
            eye_roi_h = int(fh * 0.6)
            roi_gray_eye = gray[fy:fy + eye_roi_h, fx:fx + fw]

            eyes = self.eye_cascade.detectMultiScale(
                roi_gray_eye,
                scaleFactor=1.1,
                minNeighbors=4,
                minSize=(22, 22)
            )

            # Secondary fallback eye cascade if primary found nothing
            if len(eyes) == 0:
                eyes = self.eye_alt_cascade.detectMultiScale(
                    roi_gray_eye,
                    scaleFactor=1.1,
                    minNeighbors=4,
                    minSize=(22, 22)
                )

            # Map coordinates relative to whole frame
            detected_eyes = []
            for (ex, ey, ew, eh) in eyes:
                detected_eyes.append((fx + ex, fy + ey, ew, eh))
            telemetry["eyes"] = detected_eyes

            # If face is visible but 0 eyes are detected, eyes are closed
            if len(detected_eyes) == 0:
                telemetry["eyes_closed"] = True
                if self.eye_closed_start_time is None:
                    self.eye_closed_start_time = current_time
                elapsed_eye = current_time - self.eye_closed_start_time
                telemetry["eye_closed_duration"] = elapsed_eye
                telemetry["eye_closed_ratio"] = min(1.0, elapsed_eye / self.eye_close_threshold)

                if elapsed_eye >= self.eye_close_threshold:
                    telemetry["drowsy_reasons"].append(f"Eyes Closed ({elapsed_eye:.1f}s)")
            else:
                self.eye_closed_start_time = None
                telemetry["eyes_closed"] = False
                telemetry["eye_closed_duration"] = 0.0
                telemetry["eye_closed_ratio"] = 0.0

            # --- 3. YAWN / MOUTH DETECTION ---
            # Examine lower 35% of face ROI
            mouth_y_start = fy + int(fh * 0.65)
            mouth_y_end = fy + fh
            roi_mouth_gray = gray[mouth_y_start:mouth_y_end, fx:fx + fw]

            # Approximate mouth opening via thresholding dark oral cavity
            if roi_mouth_gray.size > 0:
                _, mouth_thresh = cv2.threshold(roi_mouth_gray, 50, 255, cv2.THRESH_BINARY_INV)
                cavity_ratio = np.sum(mouth_thresh == 255) / float(roi_mouth_gray.size)

                if cavity_ratio > 0.28:
                    if self.yawn_start_time is None:
                        self.yawn_start_time = current_time
                    yawn_elapsed = current_time - self.yawn_start_time
                    telemetry["yawn_detected"] = True
                    telemetry["yawn_duration"] = yawn_elapsed
                    if yawn_elapsed >= self.yawn_time_threshold:
                        telemetry["drowsy_reasons"].append(f"Prolonged Yawning ({yawn_elapsed:.1f}s)")
                else:
                    self.yawn_start_time = None
        else:
            # Face lost: reset tracking positions
            self.last_face_y = None
            self.eye_closed_start_time = None
            self.yawn_start_time = None
            telemetry["status_text"] = "Searching for driver..."
            telemetry["status_level"] = "ALERT"

        # --- 4. PRUNE OLD HEAD NODS ---
        self.nod_timestamps = [t for t in self.nod_timestamps if current_time - t <= self.nod_window_time]
        telemetry["nod_count"] = len(self.nod_timestamps)

        if len(self.nod_timestamps) >= self.nod_count_max:
            telemetry["drowsy_reasons"].append(f"Frequent Nodding ({len(self.nod_timestamps)}x in 10s)")

        # --- 5. COMPUTE ALERTNESS SCORE (0 - 100%) ---
        score = 100
        # Penalties:
        if telemetry["eyes_closed"]:
            score -= int(telemetry["eye_closed_ratio"] * 60)
        score -= min(40, len(self.nod_timestamps) * 15)
        if telemetry["yawn_detected"]:
            score -= 20
        if not telemetry["face_detected"]:
            score = 70 # Neutral standby score

        score = max(0, min(100, score))
        telemetry["alertness_score"] = score

        # --- 6. AGGREGATE DROWSINESS DECISION ---
        if len(telemetry["drowsy_reasons"]) > 0 or score < 40:
            telemetry["drowsy_detected"] = True
            telemetry["status_level"] = "CRITICAL"
            reasons_str = " & ".join(telemetry["drowsy_reasons"]) if telemetry["drowsy_reasons"] else "Low Alertness"
            telemetry["status_text"] = f"CRITICAL: {reasons_str}"
            if not self.in_drowsy_event:
                self.in_drowsy_event = True
                self.total_drowsy_events += 1
        elif len(self.nod_timestamps) >= 1 or (telemetry["eyes_closed"] and telemetry["eye_closed_duration"] > 0.8):
            telemetry["status_level"] = "WARNING"
            telemetry["status_text"] = "WARNING: Signs of fatigue"
            self.in_drowsy_event = False
        else:
            telemetry["status_level"] = "ALERT"
            telemetry["status_text"] = "DRIVER STATUS: ALERT & SAFE"
            self.in_drowsy_event = False

        return telemetry
