# Hill Climb Racing Hand Gesture Controller

Control your vehicle using hand gestures! This program uses MediaPipe and OpenCV to track your hand and simulate keyboard presses for Hill Climb Racing.

## 🛠 Prerequisites
- Python 3.10+
- Webcam
- Hill Climb Racing game (Windowed mode recommended)

## 🚀 How to Run
1. Install dependencies:
   ```bash
   pip install mediapipe opencv-python pydirectinput
   ```
2. Run the script:
   ```bash
   python HillClimbController.py
   ```

## 🎮 Controls
| Action | Hand Gesture | Key Simulated |
| :--- | :--- | :--- |
| **Accelerate** | Full Palm Open (5 fingers) | `Right Arrow` |
| **Brake / Reverse** | Full Fist Closed (0 fingers) | `Left Arrow` |
| **Neutral** | Partial hand (1-3 fingers) | (None) |

## 💡 Tips
- Make sure your hand is well-lit.
- Keep the webcam at a steady angle.
- Use **Windowed Mode** for the game so you can see both the game and the controller window.
- The program uses `pydirectinput`, which works with most games that block standard `pyautogui` inputs.

## 📁 File Structure
- `HillClimbController.py`: The main loop and gesture-to-key logic.
- `HandTrackingModule.py`: Reusable module for hand detection.
