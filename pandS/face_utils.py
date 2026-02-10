import cv2

def initialize_camera():
    camera = cv2.VideoCapture(0)
    face_detector = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )
    return camera, face_detector

def detect_faces(camera, face_detector):
    ret, frame = camera.read()
    if not ret:
        return None, []

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_detector.detectMultiScale(gray, 1.3, 5)

    return frame, faces
