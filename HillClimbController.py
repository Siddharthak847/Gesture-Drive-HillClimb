import cv2
import pydirectinput
import HandTrackingModule as htm
import time
import os
import threading
import pyttsx3
import math
import json

# Load Configuration
def load_config():
    try:
        with open('config.json', 'r') as f:
            return json.load(f)
    except:
        return {
            "gestures": {"accelerate": "right", "brake": "left", "nitro": "n", "reset": "r"},
            "thresholds": {"stability": 3, "tilt_angle": 15, "detection_con": 0.8},
            "calibration": {"neutral_tilt": 0}
        }

CONFIG = load_config()
WIDTH, HEIGHT = 640, 480

class VoiceManager:
    def __init__(self):
        self.last_text = ""
        self.lock = threading.Lock()

    def _speak_thread(self, text):
        try:
            engine = pyttsx3.init()
            engine.setProperty('rate', 190)
            engine.say(text)
            engine.runAndWait()
            del engine
        except Exception as e:
            print(f"Voice Error: {e}")

    def speak(self, text):
        if text != self.last_text:
            threading.Thread(target=self._speak_thread, args=(text,), daemon=True).start()
            self.last_text = text

class FastCamera:
    """Threaded camera capture for low latency"""
    def __init__(self, src=0):
        self.cap = cv2.VideoCapture(src)
        self.cap.set(3, WIDTH)
        self.cap.set(4, HEIGHT)
        self.grabbed, self.frame = self.cap.read()
        self.started = False
        self.read_lock = threading.Lock()

    def start(self):
        if self.started: return
        self.started = True
        self.thread = threading.Thread(target=self.update, args=())
        self.thread.daemon = True
        self.thread.start()
        return self

    def update(self):
        while self.started:
            grabbed, frame = self.cap.read()
            with self.read_lock:
                self.grabbed = grabbed
                self.frame = frame

    def read(self):
        with self.read_lock:
            frame = self.frame.copy() if self.frame is not None else None
            return self.grabbed, frame

    def stop(self):
        self.started = False
        self.cap.release()

def get_tilt_angle(lm_list):
    """Calculates the tilt angle of the hand based on wrist and middle finger base"""
    if len(lm_list) < 10: return 0
    # Use landmark 0 (wrist) and 9 (middle finger MCP)
    p1 = lm_list[0]
    p2 = lm_list[9]
    
    dx = p2[1] - p1[1]
    dy = p2[2] - p1[2]
    
    # Calculate angle in degrees
    angle = math.degrees(math.atan2(dy, dx)) + 90
    return angle

def main():
    camera = FastCamera().start()
    voice = VoiceManager()
    
    print("Initializing Hand Detector...")
    detector = htm.HandDetector(max_hands=1, detection_con=CONFIG["thresholds"]["detection_con"])

    current_key = None
    last_status = "IDLE"
    stability_counter = 0
    neutral_tilt = CONFIG["calibration"]["neutral_tilt"]
    
    def press_key(key):
        nonlocal current_key
        if current_key != key:
            if current_key: pydirectinput.keyUp(current_key)
            if key: pydirectinput.keyDown(key)
            current_key = key

    print("\n--- Gesture Drive Pro Active ---")
    print("C: Calibrate | Q: Quit")
    voice.speak("System ready. Calibrate if needed.")

    while True:
        success, img = camera.read()
        if not success: break
        
        img = cv2.flip(img, 1)
        img = detector.find_hands(img)
        lm_list = detector.find_position(img)

        raw_status = "IDLE"
        status_color = (100, 100, 100)
        current_tilt = 0

        if len(lm_list) != 0:
            fingers = detector.fingers_up()
            # USE ONLY THE 4 MAIN FINGERS (Ignore index 0/thumb)
            main_fingers = fingers[1:] 
            up_count = sum(main_fingers)
            current_tilt = get_tilt_angle(lm_list) - neutral_tilt
            
            # --- ROCK SOLID GESTURE LOGIC ---
            is_open_palm = up_count >= 3  # 3 or 4 fingers = GAS
            is_fist = up_count <= 1       # 0 or 1 finger = BRAKE
            
            is_tilt_right = current_tilt > CONFIG["thresholds"]["tilt_angle"]
            is_tilt_left = current_tilt < -CONFIG["thresholds"]["tilt_angle"]

            # Priority Mapping
            if is_tilt_right:
                raw_status = "STEER RIGHT"
                status_color = (255, 165, 0)
            elif is_tilt_left:
                raw_status = "STEER LEFT"
                status_color = (255, 165, 0)
            elif is_open_palm:
                raw_status = "ACCELERATING"
                status_color = (0, 255, 0)
            elif is_fist:
                raw_status = "BRAKING"
                status_color = (0, 0, 255)
            else:
                raw_status = "NEUTRAL"
                status_color = (255, 255, 255)
        else:
            raw_status = "NO HAND"
            up_count = 0

        # Stability logic
        if raw_status == last_status:
            stability_counter += 1
        else:
            stability_counter = 0
            last_status = raw_status

        if stability_counter >= CONFIG["thresholds"]["stability"]:
            if raw_status == "ACCELERATING": press_key(CONFIG["gestures"]["accelerate"])
            elif raw_status == "BRAKING": press_key(CONFIG["gestures"]["brake"])
            elif raw_status == "STEER RIGHT": press_key('right')
            elif raw_status == "STEER LEFT": press_key('left')
            else: press_key(None)

        # UI Rendering
        overlay = img.copy()
        cv2.rectangle(overlay, (0, 0), (WIDTH, 80), (20, 20, 20), -1)
        img = cv2.addWeighted(overlay, 0.6, img, 0.4, 0)

        cv2.putText(img, f"STATUS: {raw_status}", (20, 45), cv2.FONT_HERSHEY_DUPLEX, 0.7, status_color, 2)
        cv2.putText(img, f"TILT: {int(current_tilt)}", (WIDTH - 150, 45), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)

        # Tilt Visualizer
        center_x, center_y = WIDTH // 2, HEIGHT - 50
        cv2.line(img, (center_x - 50, center_y), (center_x + 50, center_y), (100, 100, 100), 2)
        tilt_x = int(center_x + math.sin(math.radians(current_tilt)) * 50)
        tilt_y = int(center_y - math.cos(math.radians(current_tilt)) * 50)
        cv2.line(img, (center_x, center_y), (tilt_x, tilt_y), status_color, 4)

        cv2.imshow("Gesture Drive Pro", img)
        
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'): break
        elif key == ord('c'):
            neutral_tilt = get_tilt_angle(lm_list) if len(lm_list) > 0 else 0
            CONFIG["calibration"]["neutral_tilt"] = neutral_tilt
            with open('config.json', 'w') as f: json.dump(CONFIG, f)
            voice.speak("Calibrated.")

    press_key(None)
    camera.stop()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
