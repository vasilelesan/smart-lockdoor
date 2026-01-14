# web_server.py
import network
import socket
import json
import config
from shared import state

class WebServer:
    def __init__(self):
        print("[Server] Starting AP...")
        self.ap = network.WLAN(network.AP_IF)
        self.ap.config(essid=config.SSID, password=config.PASS)
        self.ap.active(True)
        
        while not self.ap.active():
            pass
        print(f"[Server] AP Active. IP: {self.ap.ifconfig()[0]}")

    def get_ui_data(self):
        text = state.status.upper()
        
        # Logica culori
        if "GRANTED" in text or "OPEN" in text or "SAVED" in text:
            bg, tx, icon = "#144528", "#4cd964", "🔓"
        elif "DENIED" in text or "ERROR" in text or "CHAOTIC" in text:
            bg, tx, icon = "#4a1212", "#ff3b30", "⛔"
        elif "TRAINING" in text or "PROGRAMMING" in text:
            bg, tx, icon = "#4d3e08", "#ffcc00", ⚙️"
        elif "DETECTED" in text or "ANALYZING" in text:
            bg, tx, icon = "#0d2b4a", "#5ac8fa", "👀"
        else:
            bg, tx, icon = "#2c2c2e", "#aeaeb2", "🔒"
            
        return {
            "status": state.status,
            "last_event": state.last_event,
            "bg": bg,
            "tx": tx,
            "icon": icon
        }

    def get_html(self):
        return """<!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <title>Smart Lock Dashboard</title>
            <meta name="viewport" content="width=device-width, initial-scale=1, user-scalable=no">
            <meta name="apple-mobile-web-app-capable" content="yes">
            <style>
                body { background-color: #121212; font-family: sans-serif; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; color: #fff; overflow: hidden; }
                .card { background: #1e1e1e; width: 95%; max-width: 750px; min-height: 65vh; padding: 40px; border-radius: 40px; text-align: center; border: 1px solid #333; display: flex; flex-direction: column; justify-content: space-between; }
                h2 { color: #fff; font-size: 2rem; text-transform: uppercase; margin: 0 0 20px 0; }
                #status-box { flex-grow: 1; display: flex; flex-direction: column; justify-content: center; align-items: center; padding: 20px; border-radius: 30px; margin: 20px 0; border: 2px solid transparent; transition: all 0.5s ease; }
                #icon { font-size: 6rem; display: block; margin-bottom: 20px; }
                #status-text { font-size: 2.5rem; font-weight: bold; }
                .log-box { background: #252525; border: 1px solid #333; padding: 15px; border-radius: 15px; color: #888; margin-bottom: 30px; }
                .btn-fullscreen { background: #333; color: #fff; padding: 10px 20px; border-radius: 20px; display: inline-block; margin-bottom: 40px; cursor: pointer; text-transform: uppercase; font-size: 0.75rem; font-weight: bold; }
                .copyright { margin-top: 10px; font-size: 0.75rem; opacity: 0.5; }
            </style>
        </head>
        <body>
            <div class="card">
                <h2>Secure Access Dashboard</h2>
                <div id="status-box" style="background-color: #2c2c2e; color: #aeaeb2;">
                    <span id="icon">🔒</span>
                    <div id="status-text">Connecting...</div>
                </div>
                <div class="log-box">
                    <strong>Last System Event:</strong><br><span id="last-event">Waiting...</span>
                </div>
                <div class="footer-section">
                    <div class="btn-fullscreen" onclick="toggleFullScreen()">⛶ Tap for Fullscreen</div>
                    <div>Connected via WiFi Direct (AP Mode)<br>System Status: ONLINE • Battery: 100%</div>
                    <div class="copyright">© Rusu Ioana Simina & Vasile Lesan @ Sisteme Incorporate<br>Facultatea de Automatica si Calculatoare Iasi</div>
                </div>
            </div>
            <script>
                function updateData() {
                    fetch('/status').then(r => r.json()).then(d => {
                        document.getElementById('status-text').innerText = d.status;
                        document.getElementById('last-event').innerText = d.last_event;
                        document.getElementById('icon').innerText = d.icon;
                        const b = document.getElementById('status-box');
                        b.style.backgroundColor = d.bg; b.style.color = d.tx; b.style.borderColor = d.tx + '40';
                    }).catch(e => console.log(e));
                }
                setInterval(updateData, 500);
                function toggleFullScreen() { if(!document.fullscreenElement){document.documentElement.requestFullscreen()}else{if(document.exitFullscreen){document.exitFullscreen()}} }
            </script>
        </body>
        </html>
        """

    def start(self):
        addr = socket.getaddrinfo('0.0.0.0', 80)[0][-1]
        s = socket.socket()
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind(addr)
        s.listen(5)
        
        print("[Server] Listening...")
        
        while True:
            try:
                cl, addr = s.accept()
                request = cl.recv(1024)
                request_str = str(request)
                
                if "GET /status" in request_str:
                    response = json.dumps(self.get_ui_data())
                    cl.send('HTTP/1.0 200 OK\r\nContent-type: application/json\r\n\r\n')
                    cl.send(response)
                else:
                    cl.send('HTTP/1.0 200 OK\r\nContent-type: text/html; charset=utf-8\r\n\r\n')
                    cl.send(self.get_html())
                
                cl.close()
            except OSError as e:
                cl.close()
                print('Connection closed error')
