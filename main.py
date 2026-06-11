import os
import sys
import django

# ✅ Add project directory to Python path
project_dir = os.path.join(os.path.dirname(__file__), 'project')
sys.path.insert(0, project_dir)

import cv2

# ✅ IMPORTANT: Replace with YOUR project name
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'drowsiness_project.settings')
django.setup()

from django.contrib.auth.models import User
from detection.models import DetectionLog


def start_detection(current_username):
    try:
        user = User.objects.get(username=current_username)
    except User.DoesNotExist:
        print("User not found")
        return

    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    eye_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + 'haarcascade_eye.xml')

    cap = cv2.VideoCapture(0)

    sleep_counter = 0
    drowsy_logged = False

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

            eyes = eye_cascade.detectMultiScale(roi_gray)

            # 👁️ Eye logic
            if len(eyes) == 0:
                sleep_counter += 1
            else:
                sleep_counter = 0
                drowsy_logged = False

            # 🚨 Detection
            if sleep_counter > 20:
                cv2.putText(frame, "DROWSY ALERT!", (x, y-10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

                if not drowsy_logged:
                    DetectionLog.objects.create(
                        driver=user,
                        status="Drowsiness Detected"
                    )
                    print("✅ Log saved")
                    drowsy_logged = True

            # Draw eyes
            for (ex, ey, ew, eh) in eyes:
                cv2.rectangle(roi_color, (ex, ey),
                              (ex+ew, ey+eh), (0, 255, 0), 1)

        cv2.imshow("Driver Drowsiness Detection", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == '__main__':
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python main.py <username>")
        print("Example: python main.py john_driver")
        sys.exit(1)
    
    current_username = sys.argv[1]
    print(f"🚀 Starting drowsiness detection for user: {current_username}")
    start_detection(current_username)
