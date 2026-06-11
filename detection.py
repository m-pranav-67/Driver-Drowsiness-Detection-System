import cv2
from datetime import datetime

def start_detection(current_user, log_callback=None):
    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    eye_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + 'haarcascade_eye.xml')
    mouth_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + 'haarcascade_smile.xml')

    cap = cv2.VideoCapture(0)

    sleep_counter = 0
    yawn_counter = 0

    # 🚨 NEW: prevent repeated logging
    drowsy_logged = False
    yawn_logged = False

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)

        for (x, y, w, h) in faces:
            cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)

            roi_gray = gray[y:y+h, x:x+w]
            roi_color = frame[y:y+h, x:x+w]

            eyes = eye_cascade.detectMultiScale(roi_gray, 1.3, 5)
            mouth = mouth_cascade.detectMultiScale(roi_gray, 1.7, 11)

            # 👁️ Eye detection
            if len(eyes) == 0:
                sleep_counter += 1
            else:
                sleep_counter = 0
                drowsy_logged = False  # reset when eyes open

            if sleep_counter > 20:
                cv2.putText(frame, "DROWSY ALERT!", (x, y-10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

                # ✅ Log ONLY once per event
                if log_callback and not drowsy_logged:
                    log_callback(current_user, "Drowsiness Detected")
                    drowsy_logged = True

            # 👄 Mouth detection
            if len(mouth) > 0:
                yawn_counter += 1
            else:
                yawn_counter = 0
                yawn_logged = False

            if yawn_counter > 15:
                cv2.putText(frame, "YAWNING!", (x, y+h+20),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 0), 2)

                if log_callback and not yawn_logged:
                    log_callback(current_user, "Yawning Detected")
                    yawn_logged = True

            # Draw rectangles
            for (ex, ey, ew, eh) in eyes:
                cv2.rectangle(roi_color, (ex, ey),
                              (ex+ew, ey+eh), (0, 255, 0), 1)

            for (mx, my, mw, mh) in mouth:
                cv2.rectangle(roi_color, (mx, my),
                              (mx+mw, my+mh), (255, 255, 0), 1)

        cv2.imshow("Driver Drowsiness Detection", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()