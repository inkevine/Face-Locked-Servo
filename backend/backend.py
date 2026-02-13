import asyncio
import websockets
import paho.mqtt.client as mqtt
import json
import logging
import sys

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)

# CONFIG
TEAM_ID = "team09"
MQTT_TOPIC = f"vision/{TEAM_ID}/movement"
MQTT_BROKER = "localhost"
MQTT_PORT = 1883
WS_HOST = "0.0.0.0"
WS_PORT = 9002

connected_clients = set()

def on_message(client, userdata, msg):
    """Callback when a message is received from MQTT."""
    try:
        payload = msg.payload.decode()
        logger.debug(f"Received MQTT message: {payload}")
        # schedule broadcast in the running loop
        asyncio.run_coroutine_threadsafe(broadcast(payload), loop)
    except Exception as e:
        logger.error(f"Error in MQTT on_message: {e}")

async def broadcast(message):
    """Broadcast message to all connected WebSocket clients."""
    if not connected_clients:
        return

    logger.info(f"Broadcasting to {len(connected_clients)} clients: {message}")
    
    # Create tasks for all sends to perform them concurrently
    await asyncio.gather(
        *[send_to_client(ws, message) for ws in connected_clients.copy()],
        return_exceptions=True
    )

async def send_to_client(ws, message):
    """Send message to a single client and handle disconnection."""
    try:
        await ws.send(message)
    except websockets.exceptions.ConnectionClosed:
        connected_clients.discard(ws)
    except Exception as e:
        logger.error(f"Error sending to client: {e}")
        connected_clients.discard(ws)

async def handler(websocket):
    """Handle new WebSocket connections."""
    logger.info(f"New client connected: {websocket.remote_address}")
    connected_clients.add(websocket)
    try:
        await websocket.wait_closed()
    finally:
        logger.info(f"Client disconnected: {websocket.remote_address}")
        connected_clients.discard(websocket)

# MQTT setup
mqtt_client = mqtt.Client(client_id=f"{TEAM_ID}_backend")
mqtt_client.on_message = on_message

try:
    mqtt_client.connect(MQTT_BROKER, MQTT_PORT)
    mqtt_client.subscribe(MQTT_TOPIC)
    mqtt_client.loop_start()
    logger.info(f"Subscribed to MQTT topic: {MQTT_TOPIC}")
except Exception as e:
    logger.error(f"Failed to connect to MQTT broker: {e}")
    sys.exit(1)

async def main():
    """Main entry point for the WebSocket server."""
    async with websockets.serve(handler, WS_HOST, WS_PORT):
        logger.info(f"WebSocket server running on ws://{WS_HOST}:{WS_PORT}")
        await asyncio.Future()  # run forever

if __name__ == "__main__":
    try:
        loop = asyncio.get_event_loop()
        loop.run_until_complete(main())
    except KeyboardInterrupt:
        logger.info("Server shutting down...")
    finally:
        mqtt_client.loop_stop()
        mqtt_client.disconnect()
