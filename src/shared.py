# shared.py

class SharedState:
    def __init__(self):
        self.status = "System Booting..."
        self.last_event = "Waiting for events..."

# Instanta globala folosita de toate modulele
state = SharedState()
