# main.py
import _thread
from web_server import WebServer
from lock_logic import KnockLock

print("=== STARTING SMART LOCK SYSTEM ===")

# 1. Initializare Server Web
server = WebServer()

# 2. Initializare Incuietoare
lock = KnockLock()

# 3. Pornire Thread-uri
# Serverul ruleaza pe Core 1 (Background)
_thread.start_new_thread(server.start, ())

# Incuietoarea ruleaza pe Core 0 (Main Loop)
try:
    lock.run()
except KeyboardInterrupt:
    print("System Stopped")
