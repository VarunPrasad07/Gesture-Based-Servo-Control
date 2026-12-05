import cv2
import mediapipe as mp
import socket
import time
import math

# ---------------- CONFIGURATION ----------------

NODEMCU_IP = "192.168.137.50"   # IP printed on Serial Monitor
UDP_PORT = 4210

RESEND_INTERVAL = 0.2          # resend even if unchanged (UDP can drop packets)
CAM_W, CAM_H = 640, 480
NAMES = ["Thumb", "Index", "Middle", "Ring", "Little"]
FINGER_POINTS = [(8, 6), (12, 10), (16, 14), (20, 18)]

# ---------------- UDP ----------------

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.setblocking(False)

def send_servos(values):
    try:
        sock.sendto(bytes(values), (NODEMCU_IP, UDP_PORT))
        print("Sent:", values)          # DEBUG LINE
    except OSError as e:
        print("Send error:", e)         # DEBUG LINE

# ---------------- FINGER DETECTION ----------------

def detect_fingers(lm):
    thumb_tip, thumb_ip, index_mcp = lm[4], lm[3], lm[5]

    tip_dist = math.hypot(thumb_tip.x - index_mcp.x, thumb_tip.y - index_mcp.y)
    ip_dist = math.hypot(thumb_ip.x - index_mcp.x, thumb_ip.y - index_mcp.y)

    fingers = [180 if tip_dist > ip_dist * 1.2 else 0]

    for tip, pip in FINGER_POINTS:
        fingers.append(180 if lm[tip].y < lm[pip].y else 0)

    return fingers

# ---------------- MAIN ----------------

def main():
    mp_hands = mp.solutions.hands
    mp_draw = mp.solutions.drawing_utils

    hands = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=1,
        model_complexity=0,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.6
    )

    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAM_W)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAM_H)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

    servo_values = [0, 0, 0, 0, 0]
    last_sent = None
    last_send_time = 0
    prev_time = time.time()
    fps = 0.0

    try:
        while True:
            success, frame = cap.read()
            if not success:
                break

            frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            rgb.flags.writeable = False
            results = hands.process(rgb)

            if results.multi_hand_landmarks:
                hand = results.multi_hand_landmarks[0]
                mp_draw.draw_landmarks(frame, hand, mp_hands.HAND_CONNECTIONS)
                servo_values = detect_fingers(hand.landmark)

                for i, name in enumerate(NAMES):
                    cv2.putText(frame, f"{name}: {servo_values[i]}",
                                (20, 40 + i * 35), cv2.FONT_HERSHEY_SIMPLEX,
                                0.7, (0, 255, 0), 2)
            else:
                servo_values = [0, 0, 0, 0, 0]

            # Send on change, or periodically as keep-alive
            now = time.time()
            if servo_values != last_sent or now - last_send_time >= RESEND_INTERVAL:
                send_servos(servo_values)
                last_sent = list(servo_values)
                last_send_time = now

            fps = 0.9 * fps + 0.1 * (1.0 / max(now - prev_time, 1e-6))
            prev_time = now
            cv2.putText(frame, f"FPS: {fps:.1f}", (CAM_W - 150, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)

            cv2.imshow("Hand Tracking - 5 Servo Control", frame)

            if cv2.waitKey(1) & 0xFF == 27:
                break
    finally:
        cap.release()
        hands.close()
        sock.close()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
