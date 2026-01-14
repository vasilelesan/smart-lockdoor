# config.py
from machine import Pin

# --- WiFi Config ---
SSID = 'SECURE_DOOR'
PASS = 'admin1234'

# --- Hardware Pins ---
PIN_SENSOR = 16
PIN_BUTTON = 14
PIN_BUZZER = 15
PIN_SERVO  = 0
PIN_LED_G  = 18
PIN_LED_R  = 19
PIN_LED_Y  = 20

# --- Logic Constants ---
SERVO_CLOSED = 90
SERVO_OPEN   = 0
TOLERANCE    = 250  # ms
TIMEOUT      = 3000 # ms