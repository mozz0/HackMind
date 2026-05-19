#!/usr/bin/env python3
"""HackMind — Session Player 🎯

Chains multiple brainwave states into a timed session.
Plays each segment, announces state changes via console.
"""

import os, sys, json, time, subprocess

BASE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(BASE, "assets")

# Pre-built sessions
SESSIONS = {
    "learn-fast": {
        "label": "📚 Learn Fast",
        "total": 25,
        "steps": [
            ("beta", 10, "⚡ Absorb — read or listen to structured content"),
            ("theta", 10, "🧘 Organize — close eyes, let it settle"),
            ("gamma", 5,  "🔥 Connect — insight triggers, ask 'what links?'"),
        ]
    },
    "deep-work": {
        "label": "🎯 Deep Work",
        "total": 40,
        "steps": [
            ("alpha", 5,   "🌊 Center — breathe, prepare"),
            ("beta",  30,  "⚡ Execute — full concentration block"),
            ("gamma", 5,   "🔥 Review — capture insights"),
        ]
    },
    "sleep-prep": {
        "label": "💤 Sleep Prep",
        "total": 30,
        "steps": [
            ("alpha", 10, "🌊 Wind down — dim lights, slow down"),
            ("theta", 10, "🧘 Drift — let thoughts float"),
            ("delta", 10, "💤 Deep — surrender to sleep"),
        ]
    },
    "creativity": {
        "label": "🎨 Creativity Boost",
        "total": 30,
        "steps": [
            ("theta", 15, "🧘 Open — daydream, let ideas flow"),
            ("gamma", 10, "🔥 Capture — write/record everything"),
            ("alpha", 5,  "🌊 Settle — review what emerged"),
        ]
    },
    "power-nap": {
        "label": "😴 Power Nap",
        "total": 20,
        "steps": [
            ("alpha", 5,  "🌊 Unwind — detach from work mode"),
            ("theta", 10, "🧘 Nap — light sleep/rest"),
            ("delta", 5,  "💤 Recover — deep restoration burst"),
        ]
    }
}

STATE_MAP = {
    "delta": 4,
    "theta": 6,
    "alpha": 10,
    "beta":  16,
    "gamma": 40,
}

def find_asset(state, duration):
    """Find or generate the needed WAV."""
    hz = STATE_MAP.get(state, 10)
    filename = f"binaural_{hz}hz_{duration}min.wav"
    path = os.path.join(ASSETS, filename)
    
    if not os.path.exists(path):
        print(f"  ⏳ Generating {state.upper()} ({hz} Hz, {duration} min)...")
        subprocess.run([sys.executable, os.path.join(BASE, "engine.py"),
                       "binaural", str(hz), str(duration)], check=True)
    
    return path

def list_sessions():
    print("\n🧠 Available Sessions:\n")
    for name, s in SESSIONS.items():
        print(f"  {s['label']:25s} {s['total']} min")
    print()

def run_session(name):
    if name not in SESSIONS:
        print(f"❌ Session '{name}' not found. Available: {', '.join(SESSIONS.keys())}")
        return
    
    session = SESSIONS[name]
    total = session["total"]
    
    print(f"\n{'='*50}")
    print(f"  {session['label']}")
    print(f"  Duration: {total} min")
    print(f"{'='*50}\n")
    
    for i, (state, duration, intention) in enumerate(session["steps"], 1):
        print(f"─── Step {i}/{len(session['steps'])}: {intention}")
        print(f"    {STATE_MAP[state]:>3} Hz {state.upper():6s}  |  {duration} min")
        
        path = find_asset(state, duration)
        
        if os.path.exists(path):
            print(f"    ▶️  Playing...")
            proc = subprocess.Popen(["paplay", path],
                                   stdout=subprocess.DEVNULL,
                                   stderr=subprocess.DEVNULL)
            
            # Wait while showing a timer
            for remaining in range(duration * 60, 0, -1):
                mins, secs = divmod(remaining, 60)
                print(f"\r    ⏱  {mins:02d}:{secs:02d} remaining", end="")
                time.sleep(1)
            
            proc.terminate()
            proc.wait()
            print(f"\r    ✅ Done               ")
    
    print(f"\n{'='*50}")
    print(f"  ✅ Session complete — {total} min")
    print(f"  Take a moment before jumping back in.")
    print(f"{'='*50}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 hackmind/player.py <session>")
        list_sessions()
        sys.exit(1)
    
    run_session(sys.argv[1])
