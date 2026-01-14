# lock_logic.py
import time
from machine import Pin, PWM
import config
from shared import state

class KnockLock:
    def __init__(self):
        # Hardware Setup din config
        self.sensor = Pin(config.PIN_SENSOR, Pin.IN)
        self.button = Pin(config.PIN_BUTTON, Pin.IN, Pin.PULL_UP) 
        self.buzzer = Pin(config.PIN_BUZZER, Pin.OUT)
        self.servo = PWM(Pin(config.PIN_SERVO))
        self.servo.freq(50)
        
        # LEDs
        self.led_green  = Pin(config.PIN_LED_G, Pin.OUT) 
        self.led_red    = Pin(config.PIN_LED_R, Pin.OUT) 
        self.led_yellow = Pin(config.PIN_LED_Y, Pin.OUT) 

        # Model de batai (initial)
        self.secret_rhythm = [500, 500] 

    def log(self, status_text, log_text=None):
        clean_status = status_text.replace(">>> ", "").replace("<<<", "")
        # Update shared state
        state.status = clean_status
        if log_text:
            state.last_event = log_text
        print(f"[Lock] {status_text}")

    def set_servo_raw(self, angle):
        duty = int((angle / 180) * 6500 + 1500)
        self.servo.duty_u16(duty)

    def servo_smooth(self, start_angle, end_angle):
        self.log("Opening Door...", "Servo Active")
        current = float(start_angle)
        target = float(end_angle)
        SPEED = 0.06 
        
        while abs(current - target) > 0.5:
            current = current + (target - current) * SPEED
            self.set_servo_raw(current)
            time.sleep(0.02)
        self.set_servo_raw(target)

    def beep(self, duration, count=1):
        for _ in range(count):
            self.buzzer.value(1)
            time.sleep(duration)
            self.buzzer.value(0)
            time.sleep(0.05)

    def flash_led(self, led, count):
        for _ in range(count):
            led.value(1)
            time.sleep(0.1)
            led.value(0)
            time.sleep(0.1)

    def listen_knocks(self):
        intervals = [] 
        
        while self.sensor.value() == 0:
            time.sleep(0.01)
        
        self.log("Detecting Knocks...", "Listening...")
        self.beep(0.05)
        self.led_red.value(1) 
        
        last_knock_time = time.ticks_ms()
        time.sleep(0.2) 
        self.led_red.value(0)
        
        while True:
            current_time = time.ticks_ms()
            if time.ticks_diff(current_time, last_knock_time) > config.TIMEOUT:
                break 
                
            if self.sensor.value() == 1:
                diff = time.ticks_diff(current_time, last_knock_time)
                intervals.append(diff)
                
                print(f"   Interval: {diff}ms")
                self.beep(0.05)
                self.led_red.value(1) 
                
                last_knock_time = current_time
                time.sleep(0.2)
                self.led_red.value(0)

        return intervals

    def train_mode(self):
        self.log("Programming Mode", "User held button 3s")
        self.led_yellow.value(1)
        self.beep(0.5)
        
        samples = []
        REPEATS = 3 
        
        for i in range(REPEATS):
            self.log(f"Knock Now ({i+1}/{REPEATS})", "Waiting for input pattern")
            self.flash_led(self.led_red, 2) 
            
            new_data = self.listen_knocks()
            
            if len(new_data) == 0:
                self.log("Error: No Input", "Training timed out")
                self.beep(1)
                self.led_yellow.value(0)
                return
            
            samples.append(new_data)
            time.sleep(1)

        self.log("Analyzing...", "Verifying consistency")
        
        target_len = len(samples[0])
        for s in samples:
            if len(s) != target_len:
                self.log("Failed: Mismatch", "Knock count differs")
                self.beep(1, 3)
                self.led_yellow.value(0)
                return

        final_model = []
        for i in range(target_len):
            values = [s[i] for s in samples]
            variation = max(values) - min(values)
            
            if variation > config.TOLERANCE:
                self.log("Failed: Too Chaotic", f"Var: {variation}ms")
                self.led_red.value(1); self.buzzer.value(1)
                time.sleep(1.5)
                self.led_red.value(0); self.buzzer.value(0)
                self.led_yellow.value(0) 
                return 
                
            avg_val = int(sum(values) / REPEATS)
            final_model.append(avg_val)
        
        self.secret_rhythm = final_model
        self.log("Pattern Saved!", "New code accepted")
        
        self.led_yellow.value(0)
        self.flash_led(self.led_green, 3)
        self.beep(0.1, 3) 

    def run(self):
        self.log("System Ready", "Secure Door v2.0")
        self.set_servo_raw(config.SERVO_CLOSED)

        while True:
            # A. Check Training Button
            if self.button.value() == 0:
                start_press = time.ticks_ms()
                while self.button.value() == 0:
                    time.sleep(0.1)
                
                duration = time.ticks_diff(time.ticks_ms(), start_press)
                if duration > 2000: 
                    self.train_mode()
                    self.log("Waiting...", "Monitoring sensor")
                    continue 

            # B. Security Mode
            if self.sensor.value() == 1:
                self.log("Activity Detected", "Analyzing vibration...")
                input_rhythm = self.listen_knocks()
                
                if len(input_rhythm) > 0:
                    match = True
                    if len(input_rhythm) != len(self.secret_rhythm):
                        match = False
                    else:
                        for i in range(len(self.secret_rhythm)):
                            diff = abs(input_rhythm[i] - self.secret_rhythm[i])
                            if diff > config.TOLERANCE:
                                match = False
                                break
                    
                    if match:
                        self.log("Access Granted", "Pattern Matched")
                        self.led_green.value(1)
                        self.beep(0.1, 2)
                        
                        self.servo_smooth(config.SERVO_CLOSED, config.SERVO_OPEN)
                        time.sleep(4)
                        self.servo_smooth(config.SERVO_OPEN, config.SERVO_CLOSED)
                        
                        self.led_green.value(0)
                    else:
                        self.log("Access Denied", "Incorrect Pattern")
                        self.led_red.value(1) 
                        self.beep(1)    
                        time.sleep(1)      
                        self.led_red.value(0)
                
                self.log("Waiting...", "System Idle")
