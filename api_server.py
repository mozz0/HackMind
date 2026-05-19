#!/usr/bin/env python3
"""HackMind API Server — runs alongside the HTTP server on port 9091"""

import http.server
import json
import subprocess
import os
import signal
import sys

WORKSPACE = os.path.expanduser("~/.openclaw/workspace")
HACKMIND = os.path.join(WORKSPACE, "hackmind")
ASSETS = os.path.join(HACKMIND, "assets")
PLAYER = os.path.join(HACKMIND, "player.py")
ENGINE = os.path.join(HACKMIND, "engine.py")

current_process = None

STATE_FREQ = {"delta": 4, "theta": 6, "alpha": 10, "beta": 16, "gamma": 40}

def stop_audio():
    global current_process
    if current_process:
        try:
            current_process.terminate()
            current_process.wait(timeout=2)
        except:
            current_process.kill()
        current_process = None
    # Also kill any paplay processes
    subprocess.run(["pkill", "paplay"], capture_output=True)
    return "⏹ Stopped"

def generate_and_play(state, duration):
    hz = STATE_FREQ.get(state, 10)
    filename = f"binaural_{hz}.0hz_{duration}min.wav"
    filepath = os.path.join(ASSETS, filename)
    
    if not os.path.exists(filepath):
        result = subprocess.run(
            [sys.executable, ENGINE, "binaural", str(hz), str(duration)],
            capture_output=True, text=True, timeout=120
        )
        if result.returncode != 0:
            return f"❌ Generate failed: {result.stderr[:200]}"
    
    return play_file(filename)

def play_file(filename):
    global current_process
    stop_audio()
    
    filepath = os.path.join(ASSETS, filename)
    if not os.path.exists(filepath):
        return f"❌ File not found: {filename}"
    
    current_process = subprocess.Popen(
        ["paplay", filepath],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
    )
    return f"▶ Playing {filename}"

def run_session(name):
    # First check if player.py works
    result = subprocess.run(
        [sys.executable, PLAYER, name],
        capture_output=True, text=True, timeout=10
    )
    if result.returncode != 0:
        return f"❌ Session error: {result.stderr[:200]}"
    return f"✅ Session '{name}' launched"

class Handler(http.server.BaseHTTPRequestHandler):
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
    
    def do_POST(self):
        content_len = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(content_len)) if content_len else {}
        
        action = body.get("action", "")
        
        if action == "stop":
            msg = stop_audio()
        elif action == "play":
            msg = play_file(body.get("file", ""))
        elif action == "generate":
            msg = generate_and_play(body.get("state", "alpha"), body.get("duration", 15))
        elif action == "session":
            msg = run_session(body.get("name", ""))
        else:
            msg = f"Unknown action: {action}"
        
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(msg.encode())
    
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write("HackMind API — POST actions: stop, play, generate, session".encode())
    
    def log_message(self, fmt, *args):
        pass  # quiet

if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 9091
    server = http.server.HTTPServer(("0.0.0.0", port), Handler)
    print(f"🧠 HackMind API running on port {port}")
    
    # Handle shutdown
    def shutdown(sig, frame):
        stop_audio()
        server.shutdown()
        sys.exit(0)
    signal.signal(signal.SIGINT, shutdown)
    signal.signal(signal.SIGTERM, shutdown)
    
    server.serve_forever()
