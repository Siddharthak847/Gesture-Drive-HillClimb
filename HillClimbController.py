import cv2
import pydirectinput
import HandTrackingModule as htm
import time
import os
import threading
import pyttsx3

# Parameters
WIDTH, HEIGHT = 640, 480
DETECTION_CON = 0.8

class VoiceManager:
    def __init__(self):
        self.last_text = ""
        self.lock = threading.Lock()

    def _speak_thread(self, text):
        try:
            # Initialize engine inside the thread for better compatibility
            engine = pyttsx3.init()
            engine.setProperty('rate', 190)
            engine.say(text)
            engine.runAndWait()
            # Clean up engine after speaking
            del engine
        except Exception as e:
            print(f"Voice Error: {e}")

    def speak(self, text):
        if text != self.last_text:
            threading.Thread(target=self._speak_thread, args=(text,), daemon=True).start()
            self.last_text = text

def main():
    cap = cv2.VideoCapture(0)
    cap.set(3, WIDTH)
    cap.set(4, HEIGHT)

    voice = VoiceManager()
    print("Initializing Hand Detector (Tasks API)...")
    try:
        detector = htm.HandDetector(max_hands=1, detection_con=DETECTION_CON)
    except Exception as e:
        print(f"Failed to initialize detector: {e}")
        return

    # Control & Stability States
    current_key = None
    last_status = "IDLE"
    stability_counter = 0
    STABILITY_THRESHOLD = 5 # Number of frames to confirm a gesture
    last_voice_time = 0
    VOICE_COOLDOWN = 1.2 # Seconds between voice messages

    def press_key(key):
        nonlocal current_key
        if current_key != key:
            if current_key:
                pydirectinput.keyUp(current_key)
            if key:
                pydirectinput.keyDown(key)
            current_key = key

    print("\n--- Hill Climb Racing Hand Controller Active ---")
    print("Controls: Palm Open = Gas, Fist = Brake")
    
    voice.speak("System ready.")

    while True:
        success, img = cap.read()
        if not success:
            break
        
        img = cv2.flip(img, 1)
        img = detector.find_hands(img)
        lm_list = detector.find_position(img)

        raw_status = "IDLE"
        status_color = (100, 100, 100)
        power_bar_level = 0

        if len(lm_list) != 0:
            fingers = detector.fingers_up()
            up_count = sum(fingers)
            power_bar_level = up_count * 20
            
            if up_count >= 4:
                raw_status = "ACCELERATING"
                status_color = (0, 255, 0)
            elif up_count == 0:
                raw_status = "BRAKING"
                status_color = (0, 0, 255)
            else:
                raw_status = "NEUTRAL"
                status_color = (255, 255, 255)
        else:
            raw_status = "NO HAND"

        # --- STABILITY LOGIC ---
        if raw_status == last_status:
            stability_counter += 1
        else:
            stability_counter = 0
            last_status = raw_status

        # Only act and speak if the gesture is stable
        if stability_counter >= STABILITY_THRESHOLD:
            # Execute Key Press
            if raw_status == "ACCELERATING":
                press_key('right')
            elif raw_status == "BRAKING":
                press_key('left')
            else:
                press_key(None)

            # Voice Feedback with Cooldown
            current_time = time.time()
            if current_time - last_voice_time > VOICE_COOLDOWN:
                if raw_status in ["ACCELERATING", "BRAKING", "NEUTRAL"]:
                    voice.speak(raw_status.capitalize())
                    last_voice_time = current_time
        
        status_text = raw_status

        # --- HUD RENDERING ---
        # 1. Top Bar Overlay
        overlay = img.copy()
        cv2.rectangle(overlay, (0, 0), (WIDTH, 70), (0, 0, 0), -1)
        
        # 2. Power / Fuel Bar (Simulated Fuel/Power)
        bar_x, bar_y, bar_w, bar_h = 450, 25, 150, 20
        cv2.rectangle(overlay, (bar_x, bar_y), (bar_x + bar_w, bar_y + bar_h), (50, 50, 50), -1) # Background
        fill_w = int((power_bar_level / 100) * bar_w)
        cv2.rectangle(overlay, (bar_x, bar_y), (bar_x + fill_w, bar_y + bar_h), status_color, -1) # Fill
        cv2.putText(overlay, "POWER", (bar_x - 60, bar_y + 15), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

        img = cv2.addWeighted(overlay, 0.7, img, 0.3, 0)

        # 3. Main Status Text
        cv2.putText(img, f"STATUS: {status_text}", (20, 45), cv2.FONT_HERSHEY_DUPLEX, 0.8, status_color, 2)
        
        # 4. Warnings
        if status_text == "NO HAND":
            cv2.putText(img, "WARNING: HAND LOST!", (WIDTH//2 - 100, HEIGHT//2), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

        cv2.imshow("Hill Climb Racing Controller", img)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    # Cleanup
    press_key(None)
    detector.close()
    cap.release()
    cv2.destroyAllWindows()
    print("Controller stopped.")

if __name__ == "__main__":
    main()
