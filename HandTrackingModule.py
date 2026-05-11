import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import time
import os
import urllib.request

class HandDetector:
    def __init__(self, max_hands=1, detection_con=0.7, track_con=0.5):
        self.max_hands = max_hands
        self.detection_con = detection_con
        self.track_con = track_con
        self.model_path = 'hand_landmarker.task'
        
        # Download model if not exists
        if not os.path.exists(self.model_path):
            print("Downloading hand_landmarker.task model...")
            url = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
            urllib.request.urlretrieve(url, self.model_path)
            print("Download complete.")

        # Initialize Tasks Hand Landmarker
        base_options = python.BaseOptions(model_asset_path=self.model_path)
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.VIDEO,
            num_hands=self.max_hands,
            min_hand_detection_confidence=self.detection_con,
            min_hand_presence_confidence=self.track_con,
            min_tracking_confidence=self.track_con
        )
        self.detector = vision.HandLandmarker.create_from_options(options)
        self.results = None
        self.tip_ids = [4, 8, 12, 16, 20]

    def find_hands(self, img, draw=True):
        # The Tasks API requires the image in MediaPipe format
        rgb_frame = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
        
        # timestamp is required for VIDEO mode
        timestamp_ms = int(time.time() * 1000)
        self.results = self.detector.detect_for_video(mp_image, timestamp_ms)
        
        if draw and self.results.hand_landmarks:
            for landmarks in self.results.hand_landmarks:
                for lm in landmarks:
                    h, w, _ = img.shape
                    cx, cy = int(lm.x * w), int(lm.y * h)
                    cv2.circle(img, (cx, cy), 5, (255, 0, 255), cv2.FILLED)
        return img

    def find_position(self, img):
        self.lm_list = []
        if self.results and self.results.hand_landmarks:
            # We only use the first hand detected
            my_hand = self.results.hand_landmarks[0]
            for id, lm in enumerate(my_hand):
                h, w, _ = img.shape
                cx, cy = int(lm.x * w), int(lm.y * h)
                self.lm_list.append([id, cx, cy])
        return self.lm_list

    def fingers_up(self):
        if not self.lm_list:
            return [0,0,0,0,0]
            
        fingers = []
        
        # Check if hand is Left or Right
        hand_type = "Right"
        if self.results.handedness:
            hand_type = self.results.handedness[0][0].category_name
        
        # Thumb
        # In flipped image, the logic changes
        if hand_type == "Right":
            if self.lm_list[self.tip_ids[0]][1] < self.lm_list[self.tip_ids[0] - 1][1]:
                fingers.append(1)
            else:
                fingers.append(0)
        else: # Left Hand
            if self.lm_list[self.tip_ids[0]][1] > self.lm_list[self.tip_ids[0] - 1][1]:
                fingers.append(1)
            else:
                fingers.append(0)

        # 4 Fingers (Distance-based check for orientation independence)
        # Check if the fingertip is further from the wrist (0) than the PIP joint (tip-2)
        wrist = self.lm_list[0]
        for id in range(1, 5):
            tip = self.lm_list[self.tip_ids[id]]
            pip = self.lm_list[self.tip_ids[id] - 2]
            
            import math
            dist_tip = math.sqrt((tip[1]-wrist[1])**2 + (tip[2]-wrist[2])**2)
            dist_pip = math.sqrt((pip[1]-wrist[1])**2 + (pip[2]-wrist[2])**2)
            
            if dist_tip > dist_pip:
                fingers.append(1)
            else:
                fingers.append(0)
        return fingers

    def close(self):
        self.detector.close()

if __name__ == "__main__":
    cap = cv2.VideoCapture(0)
    detector = HandDetector()
    while True:
        success, img = cap.read()
        if not success: break
        img = detector.find_hands(img)
        lm_list = detector.find_position(img)
        cv2.imshow("Test", img)
        if cv2.waitKey(1) & 0xFF == ord('q'): break
    detector.close()
    cap.release()
    cv2.destroyAllWindows()
