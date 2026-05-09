import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import os

print("Testing MediaPipe and OpenCV...")

model_path = 'hand_landmarker.task'
if not os.path.exists(model_path):
    print("Model not found!")
else:
    print(f"Model found: {model_path}")
    try:
        base_options = python.BaseOptions(model_asset_path=model_path)
        options = vision.HandLandmarkerOptions(base_options=base_options)
        detector = vision.HandLandmarker.create_from_options(options)
        print("MediaPipe Detector initialized successfully!")
        detector.close()
    except Exception as e:
        print(f"MediaPipe Init Error: {e}")

try:
    cap = cv2.VideoCapture(0)
    if cap.isOpened():
        print("Webcam found and opened successfully!")
        cap.release()
    else:
        print("Could not open webcam.")
except Exception as e:
    print(f"OpenCV Error: {e}")

print("Test finished.")
