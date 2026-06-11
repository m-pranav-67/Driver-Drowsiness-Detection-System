import cv2
import time

from django.http import StreamingHttpResponse, JsonResponse
from django.shortcuts import render
from django.contrib.auth.decorators import login_required

from detection.models import DetectionLog


# -----------------------------
# GLOBAL STATUS
# -----------------------------
DROWSY_STATUS = False


# -----------------------------
# CAMERA + DETECTION
# -----------------------------
def generate_frames(request):
    global DROWSY_STATUS

    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("❌ Camera not opened")
        return

    eye_closed_start = None
    last_logged = 0

    eye_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + 'haarcascade_eye.xml'
    )

    while True:
        success, frame = cap.read()

        if not success:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        eyes = eye_cascade.detectMultiScale(gray, 1.3, 5)

        # -----------------------------
        # DROWSINESS LOGIC
        # -----------------------------
        if len(eyes) == 0:
            if eye_closed_start is None:
                eye_closed_start = time.time()

            elapsed = time.time() - eye_closed_start

            if elapsed > 5:
                DROWSY_STATUS = True

                cv2.putText(frame, "DROWSY!", (50, 50),
                            cv2.FONT_HERSHEY_SIMPLEX, 1,
                            (0, 0, 255), 3)

                # ✅ SAVE LOG (every 5 sec max)
                if time.time() - last_logged > 5:
                    DetectionLog.objects.create(
                        driver=request.user,
                        status="Drowsiness Detected"
                    )
                    print("✅ Log saved")

                    last_logged = time.time()

        else:
            eye_closed_start = None
            DROWSY_STATUS = False

            cv2.putText(frame, "AWAKE", (50, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1,
                        (0, 255, 0), 3)

        # -----------------------------
        # STREAM FRAME
        # -----------------------------
        ret, buffer = cv2.imencode('.jpg', frame)
        if not ret:
            continue

        frame = buffer.tobytes()

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

    cap.release()


# -----------------------------
# VIDEO STREAM
# -----------------------------
@login_required
def video_feed(request):
    return StreamingHttpResponse(
        generate_frames(request),
        content_type='multipart/x-mixed-replace; boundary=frame'
    )


# -----------------------------
# DETECTION PAGE
# -----------------------------
@login_required
def detect(request):
    return render(request, 'detection.html')


# -----------------------------
# ✅ LOGS PAGE (THIS WAS MISSING)
# -----------------------------
@login_required
def logs_view(request):
    logs = DetectionLog.objects.filter(
        driver=request.user
    ).order_by('-timestamp')

    return render(request, 'logs.html', {'logs': logs})


# -----------------------------
# STATUS API
# -----------------------------
@login_required
def get_status(request):
    global DROWSY_STATUS
    return JsonResponse({"drowsy": DROWSY_STATUS})