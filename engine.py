#!/usr/bin/env python3
"""HackMind — Core Engine 🧠⚡

Audio brainwave entrainment engine.
Generates binaural beats, isochronic tones, and noise signals.
"""

import numpy as np
import wave, os, sys, json

SAMPLE_RATE = 44100
VOLUME = 0.3

# Brainwave states with their frequency ranges and descriptions
STATES = {
    "delta":   {"hz": (1, 4),   "label": "💤 Delta",     "use": "Deep sleep, healing"},
    "theta":   {"hz": (4, 8),   "label": "🧘 Theta",     "use": "Meditation, creativity"},
    "alpha":   {"hz": (8, 14),  "label": "🌊 Alpha",     "use": "Relaxed focus, calm"},
    "beta":    {"hz": (14, 30), "label": "⚡ Beta",      "use": "Active thinking, work"},
    "gamma":   {"hz": (30, 100),"label": "🔥 Gamma",     "use": "Insight, peak performance"},
    "solfeggio": {
        "174": "🌿 Pain relief",
        "285": "✨ Tissue regeneration",
        "396": "💪 Liberation from fear",
        "417": "🔄 Undoing situations",
        "528": "🧬 DNA repair / miracle",
        "639": "❤️ Relationships / connection",
        "741": "🧹 Detox / awakening",
        "852": "👁️ Intuition / return to order",
        "963": "🌀 Crown connection"
    }
}

def binaural(target_hz, duration_min, carrier_start=200, carrier_end=None):
    """Generate stereo binaural beat WAV."""
    duration_sec = duration_min * 60
    total = int(SAMPLE_RATE * duration_sec)
    t = np.linspace(0, duration_sec, total, endpoint=False)
    
    carrier = np.linspace(carrier_start, carrier_end or carrier_start, total)
    pulse = 1 + 0.15 * np.sin(2 * np.pi * target_hz * t)
    
    left = np.sin(2 * np.pi * carrier * t) * pulse
    right = np.sin(2 * np.pi * (carrier + target_hz) * t) * pulse
    
    for i in range(min(132300, total)):
        env = i / min(132300, total)
        left[i] *= env; right[i] *= env
        if i < total: left[-(i+1)] *= env; right[-(i+1)] *= env
    
    stereo = np.column_stack(
        ((left * VOLUME * 32767).astype(np.int16),
         (right * VOLUME * 32767).astype(np.int16))
    ).ravel()
    return stereo.tobytes()

def isochronic(target_hz, duration_min, base_hz=220):
    """Generate isochronic tone (pulses, works without headphones)."""
    duration_sec = duration_min * 60
    total = int(SAMPLE_RATE * duration_sec)
    t = np.linspace(0, duration_sec, total, endpoint=False)
    
    # Carrier tone with on/off pulsing at target frequency
    pulse = (np.sin(2 * np.pi * target_hz * t) > 0).astype(float)
    # Smooth the pulse edges
    pulse = np.convolve(pulse, np.hanning(100), mode='same')
    pulse = pulse / pulse.max()
    
    signal = np.sin(2 * np.pi * base_hz * t) * pulse * VOLUME
    
    for i in range(min(132300, total)):
        env = i / min(132300, total)
        signal[i] *= env
        if i < total: signal[-(i+1)] *= env
    
    mono = (signal * 32767).astype(np.int16)
    stereo = np.column_stack((mono, mono)).ravel()
    return stereo.tobytes()

def pink_noise(duration_min):
    """Generate pink noise (powerful for sleep/deep focus)."""
    duration_sec = duration_min * 60
    total = int(SAMPLE_RATE * duration_sec)
    
    white = np.random.randn(total)
    # Convert to pink noise using Voss-McCartney algorithm (simplified)
    pink = np.zeros(total)
    for i in range(1, total):
        pink[i] = pink[i-1] + (white[i] - white[i-1]) * 0.5
    pink = pink / np.max(np.abs(pink)) * VOLUME
    
    for i in range(min(132300, total)):
        env = i / min(132300, total)
        pink[i] *= env
        if i < total: pink[-(i+1)] *= env
    
    mono = (pink * 32767).astype(np.int16)
    stereo = np.column_stack((mono, mono)).ravel()
    return stereo.tobytes()

def save(filename, audio_bytes):
    """Write WAV file to assets/."""
    path = os.path.join(os.path.dirname(__file__), "assets", filename)
    with wave.open(path, 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SAMPLE_RATE)
        w.writeframes(audio_bytes)
    mb = os.path.getsize(path) / 1024 / 1024
    print(f"  ✅ Saved: {filename} ({mb:.1f} MB)")
    return path

if __name__ == "__main__":
    print("🧠 HackMind — Engine")
    print("=" * 40)
    
    if len(sys.argv) > 1:
        cmd = sys.argv[1]
        if cmd == "binaural" and len(sys.argv) >= 4:
            hz, dur = float(sys.argv[2]), int(sys.argv[3])
            print(f"  Generating binaural: {hz} Hz, {dur} min")
            audio = binaural(hz, dur)
            save(f"binaural_{hz}hz_{dur}min.wav", audio)
        elif cmd == "isochronic" and len(sys.argv) >= 4:
            hz, dur = float(sys.argv[2]), int(sys.argv[3])
            print(f"  Generating isochronic: {hz} Hz, {dur} min")
            audio = isochronic(hz, dur)
            save(f"isochronic_{hz}hz_{dur}min.wav", audio)
        elif cmd == "pink" and len(sys.argv) >= 3:
            dur = int(sys.argv[2])
            print(f"  Generating pink noise: {dur} min")
            audio = pink_noise(dur)
            save(f"pink_noise_{dur}min.wav", audio)
        elif cmd == "session" and len(sys.argv) >= 3:
            print(f"  Running session: {sys.argv[2]}")
        else:
            print("Commands: binaural <hz> <min> | isochronic <hz> <min> | pink <min> | session <name>")
    else:
        print("\nAvailable states:")
        for k, v in STATES.items():
            if k != "solfeggio":
                lo, hi = v["hz"]
                print(f"  {v['label']:20s} {lo}-{hi:3.0f} Hz  → {v['use']}")
        print("\n  solfeggio frequencies: 174-963 Hz (see docs)")
        print('\nExample: python3 hackmind/engine.py binaural 10 20')
