import network
import time
from umqtt.simple import MQTTClient
from machine import Pin, PWM
import json

# WIFI CONFIG
SSID = "Wireless1"
PASSWORD = "@RcaNyabihu2023"

# MQTT CONFIG
TEAM_ID = "team09"
BROKER = "157.173.101.159"
CLIENT_ID = "esp8266_servo_node"
TOPIC = b"vision/team09/movement"

# Hardware Setup
servo = PWM(Pin(5), freq=50)
angle = 90

def set_angle(a):
    """Set servo angle (0-180)."""
    # Mapping 0-180 to duty 40-115 (approximate for SG90)
    duty = int(40 + (a / 180) * 75)
    servo.duty(duty)

def connect_wifi():
    """Connect to WiFi and wait until successful."""
    sta = network.WLAN(network.STA_IF)
    sta.active(True)
    if not sta.isconnected():
        print('Connecting to WiFi...')
        sta.connect(SSID, PASSWORD)
        while not sta.isconnected():
            time.sleep(1)
            print('.', end='')
    print('\nWiFi connected:', sta.ifconfig())
    return sta

def mqtt_callback(topic, msg):
    """Handle incoming MQTT messages."""
    global angle
    try:
        data = json.loads(msg)
        status = data.get("status")
        
        if status == "MOVE_LEFT":
            angle -= 5
        elif status == "MOVE_RIGHT":
            angle += 5
            
        # Clamp angle between 0 and 180
        angle = max(0, min(180, angle))
        set_angle(angle)
        print("Status:", status, "Angle:", angle)
    except Exception as e:
        print("Error in callback:", e)

# Initial Setup
set_angle(angle)
sta_if = connect_wifi()

client = MQTTClient(CLIENT_ID, BROKER)
client.set_callback(mqtt_callback)

def connect_mqtt():
    """Connect to MQTT broker and subscribe to topic."""
    try:
        client.connect()
        client.subscribe(TOPIC)
        print("Connected to MQTT broker and subscribed to", TOPIC)
    except Exception as e:
        print("Failed to connect to MQTT, retrying...")
        time.sleep(5)
        connect_mqtt()

connect_mqtt()

# Main Loop
while True:
    try:
        # Check for new messages
        client.check_msg()
        
        # Monitor WiFi connection
        if not sta_if.isconnected():
            connect_wifi()
            connect_mqtt()
            
        time.sleep(0.05)
    except Exception as e:
        print("Error in main loop:", e)
        time.sleep(2)
        try:
            connect_mqtt()
        except:
            pass
