# Gesture-Based Servo Control (MediaPipe + NodeMCU)

Control five servos — one per finger — by moving your hand in front of a webcam. Python tracks the hand with OpenCV + MediaPipe and streams servo angles to a NodeMCU (ESP8266) over UDP.

## How it works
1. `hand_tracking.py` detects 21 hand landmarks with MediaPipe and works out whether each finger is open or closed.
2. The five servo values are sent as a 5-byte UDP packet to the NodeMCU on port `4210` (re-sent every 200 ms in case packets drop).
3. `Servo_Controlling_with_Python.ino` receives the packet and drives the servos.

## Hardware
| Finger | NodeMCU pin |
|---|---|
| Thumb | D1 |
| Index | D2 |
| Middle | D5 |
| Ring | D6 |
| Little | D7 |

SG90/MG90 servos (500–2400 µs pulse range). Power the servos from an external 5 V supply with a common ground.

## Setup
1. Set your WiFi name and password in `Servo_Controlling_with_Python.ino` (`WIFI_SSID`, `WIFI_PASS`) and flash it to the NodeMCU.
2. Copy the IP printed on the Serial Monitor into `NODEMCU_IP` in `hand_tracking.py`.
3. Run:
```bash
pip install opencv-python mediapipe
python hand_tracking.py
```

## Files
```
Servo_Controlling_with_Python.ino
hand_tracking.py
```

---
Author: **Varun Prasad S** · [GitHub](https://github.com/VarunPrasad07) · [LinkedIn](https://www.linkedin.com/in/varunprasad07/)
