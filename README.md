# 🧠 HackMind

> Brainwave entrainment engine. Audio tools for state control.

## 🎵 Generator commands

```bash
python3 hackmind/engine.py binaural <hz> <minutes>    # Stereo binaural beats (needs headphones)
python3 hackmind/engine.py isochronic <hz> <minutes>   # Mono pulses (works without headphones)
python3 hackmind/engine.py pink <minutes>              # Pink noise for sleep/deep focus
```

## 🧠 Brain states

| State | Hz | Use |
|-------|-----|-----|
| 💤 Delta | 1–4 | Deep sleep, healing |
| 🧘 Theta | 4–8 | Meditation, creativity |
| 🌊 Alpha | 8–14 | Relaxed focus, calm |
| ⚡ Beta | 14–30 | Active thinking, work |
| 🔥 Gamma | 30–100 | Insight, peak performance |

## 📦 Assets currently available

- `binaural_delta_15min.wav` (4 Hz) — sleep
- `binaural_theta_3min.wav` (6 Hz) — quick meditation
- `binaural_alpha_5min.wav` (10 Hz) — calm focus
- `binaural_alpha_20min.wav` (10 Hz) — extended calm
- `binaural_gamma_6min.wav` (40 Hz) — insight burst
- `binaural_gamma_10min.wav` (40 Hz) — deep insight
- `pink_noise_20min.wav` — sleep/deep focus

## 🗺️ Session Bootloader

A session is a timed sequence of states:

```
Example "Learn Fast" session:
  10 min Beta   →  absorb structured content
  10 min Theta  →  let brain organize it
   5 min Gamma  →  insight trigger
   5 min Alpha  →  integrate
```

(Pre-built session scripts coming next)
