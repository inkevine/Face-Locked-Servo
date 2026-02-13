import cv2
import paho.mqtt.client as mqtt
import json
import time
import logging
import sys

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s'
)
logger = logging.getLogger(__name__)

# ========== CONFIG ==========
TEAM_ID = "team09"
BROKER_IP = "157.173.101.159"
BROKER_PORT = 1883
TOPIC = f"vision/{TEAM_ID}/movement"

def get_status(face_x, frame_width):
    """Determine movement command based on face position."""
    center = frame_width // 2
    threshold = 50  # Deadzone in pixels

    if face_x < center - threshold:
        return "MOVE_LEFT"
    elif face_x > center + threshold:
        return "MOVE_RIGHT"
    else:
        return "CENTERED"

def main():
    # MQTT setup
    client = mqtt.Client(client_id=f"{TEAM_ID}_vision_node")
    try:
        client.connect(BROKER_IP, BROKER_PORT, 60)
        logger.info(f"Connected to MQTT broker at {BROKER_IP}")
    except Exception as e:
        logger.error(f"Failed to connect to MQTT: {e}")
        return

    # Load Haar face detector
    cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
    face_cascade = cv2.CascadeClassifier(cascade_path)
    if face_cascade.empty():
        logger.error("Failed to load cascade classifier")
        return

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        logger.error("Could not open video device")
        return

    logger.info("Vision system active. Press 'q' to exit.")

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                logger.warning("Failed to grab frame")
                break

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, 1.3, 5)

            status = "NO_FACE"
            confidence = 0.0

            if len(faces) > 0:
                # Track the largest face if multiple detected
                (x, y, w, h) = sorted(faces, key=lambda f: f[2]*f[3], reverse=True)[0]
                face_center_x = x + w // 2
                status = get_status(face_center_x, frame.shape[1])
                confidence = 0.95

                # Visual feedback
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                cv2.putText(frame, status, (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

            payload = {
                "status": status,
                "confidence": confidence,
                "timestamp": int(time.time())
            }

            client.publish(TOPIC, json.dumps(payload))
            
            # Show the frame
            cv2.imshow("Vision Control System", frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    except KeyboardInterrupt:
        logger.info("Stopping vision node...")
    finally:
        cap.release()
        cv2.destroyAllWindows()
        client.disconnect()
        logger.info("Resources released")

if __name__ == "__main__":
    main()
