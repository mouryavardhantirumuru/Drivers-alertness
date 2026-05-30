import cv2
import time
import pygame

# Initialize Pygame Mixer for Audio Alarms
pygame.mixer.init()
try:
    alarm_sound = pygame.mixer.Sound(r"C:\Users\tmvar\Downloads\alarm.wav.wav")
    print("-> Alarm sound loaded successfully!")
except Exception:
    print("Warning: 'alarm.wav' not found. Running in VISUAL ONLY mode.")
    alarm_sound = None

# --- Load OpenCV Built-in Face & Eye Detectors ---
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye_tree_eyeglasses.xml')

# --- Configuration Constants & Thresholds ---
EYE_CLOSE_TIME = 2.0         # Seconds eyes must stay closed to trigger alarm
NOD_THRESHOLD_Y = 15         # Pixels displacement for vertical head movement
NOD_WINDOW_TIME = 10.0       # Time frame to count nodding (seconds)
NOD_COUNT_MAX = 3            # Trigger alarm if >= 3 nods

# --- State Tracking Variables ---
eye_closed_start_time = None
nod_timestamps = []
last_face_y = None
alarm_playing = False

# Open Webcam
cap = cv2.VideoCapture(0)
print("Starting driver alertness monitoring... Press 'q' on the camera window to quit.")

while cap.isOpened():
    success, frame = cap.read()
    if not success:
        continue

    frame = cv2.flip(frame, 1)
    h, w, _ = frame.shape
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    
    # Detect Faces
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.3, minNeighbors=5, minSize=(100, 100))
    
    drowsy_detected = False
    status_text = "Status: Alert"
    status_color = (0, 255, 0) # Green

    if len(faces) > 0:
        # Track the largest face found
        (x, y, fw, fh) = max(faces, key=lambda b: b[2] * b[3])
        cv2.rectangle(frame, (x, y), (x + fw, y + fh), (255, 0, 0), 2)
        
        # --- 1. Head Nod Detection ---
        face_center_y = y + (fh // 2)
        if last_face_y is not None:
            # If the head suddenly drops downward significantly
            if (face_center_y - last_face_y) > NOD_THRESHOLD_Y:
                nod_timestamps.append(time.time())
                time.sleep(0.1)
        last_face_y = face_center_y

        # --- 2. Eye Closure Detection ---
        roi_gray = gray[y:y + fh, x:x + fw]
        roi_color = frame[y:y + fh, x:x + fw]
        
        # Search for eyes only inside the face area
        eyes = eye_cascade.detectMultiScale(roi_gray, scaleFactor=1.1, minNeighbors=4, minSize=(20, 20))
        
        for (ex, ey, ew, eh) in eyes:
            cv2.rectangle(roi_color, (ex, ey), (ex + ew, ey + eh), (0, 255, 255), 2)

        # If a face is visible but 0 eyes are detected, they are likely closed
        if len(eyes) == 0:
            if eye_closed_start_time is None:
                eye_closed_start_time = time.time()
            else:
                elapsed_eye_time = time.time() - eye_closed_start_time
                if elapsed_eye_time >= EYE_CLOSE_TIME:
                    drowsy_detected = True
                    status_text = f"DROWSED! Eyes Closed: {elapsed_eye_time:.1f}s"
        else:
            eye_closed_start_time = None

    # Clean up old nod timestamps outside our 10-second window
    current_time = time.time()
    nod_timestamps = [t for t in nod_timestamps if current_time - t <= NOD_WINDOW_TIME]

    if len(nod_timestamps) >= NOD_COUNT_MAX:
        drowsy_detected = True
        status_text = f"DROWSED! Frequent Nodding: {len(nod_timestamps)} times"

    # --- Telemetry UI Dashboard ---
    cv2.putText(frame, f"Nods (10s): {len(nod_timestamps)}", (30, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    
    # --- 3. Handle Alarm System ---
    if drowsy_detected:
        status_color = (0, 0, 255) # Red
        if alarm_sound and not alarm_playing:
            alarm_sound.play(loops=-1)
            alarm_playing = True
    else:
        if alarm_sound and alarm_playing:
            alarm_sound.stop()
            alarm_playing = False

    cv2.putText(frame, status_text, (30, h - 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, status_color, 2)
    cv2.imshow('Driver Alertness Monitoring System', frame)

    # Press 'q' on the camera window to safely exit
    if cv2.waitKey(5) & 0xFF == ord('q'):
        break

if alarm_sound:
    alarm_sound.stop()
cap.release()
cv2.destroyAllWindows()