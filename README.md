# The Door at the Roots - Stickman Short

A 42.67-second vertical animated short (1080x1920, 30fps) about a tiny door at the roots of the world's oldest tree.

## 🎬 Story

| Scene | Time | Description |
|-------|------|-------------|
| **Title** | -4s to 0s | "The Door at the Roots" title card over ancient tree |
| **Hook** | 0-3s | Tiny door at ancient tree roots, morning light |
| **Found** | 3-6s | Stick figure approaches with backpack |
| **Backpack** | 6-8s | Close-up: backpack bouncing |
| **Locked** | 9-13s | Door locked - no keyhole, no handle |
| **Push** | 13-17s | Figure pushes, pulls, whispers - wood holds fast |
| **Animals** | 18-22s | Squirrel claws, bird pecks, wind sings |
| **Realization** | 23-27s | No keyhole outside - only a knob within |
| **Knock** | 28-33s | Gentle knock, door swings open, golden glow |
| **Mirror** | 33-37s | Inside: mirror showing ALL TOMORROWS |
| **Leaves** | 37-42s | Figure smiles, walks on, leaves door for next seeker |
| **Credits** | 43-47s | End credits, camera pulls back |

## 🚀 Quick Start

### Option 1: Google Colab (Easiest - Free)
1. Open `stickman_short_colab.ipynb` in [Google Colab](https://colab.research.google.com/)
2. Run all cells → Downloads `stickman-short.mp4`

### Option 2: GitHub Codespaces (Free 60 hrs/month)
```bash
# Push to GitHub, open Codespace (press .), then:
npm install && npx playwright install chromium
WEB=web node render.mjs frames 0-1279
bash finish.sh "Stickman Short"
```

### Option 3: Local (Node.js 20+)
```bash
npm install
npx playwright install --with-deps chromium
WEB=web node render.mjs frames 0-1279
bash finish.sh "Stickman Short"
```

## 📁 Project Structure

```
stickman-short/
├── script.txt              # Narration script
├── voice.mp3               # TTS voiceover
├── mix_raw.wav             # Mixed audio (voice + music + SFX)
├── audio.py                # Original audio synthesis
├── audio_enhanced.py       # Enhanced 3-act music + more SFX
├── timing.py               # Word timing alignment
├── render.mjs              # Frame renderer (Playwright)
├── finish.sh               # FFmpeg encoder
├── sheet.py                # Contact sheet generator
├── work/phrases.json       # Frame-perfect timing data
├── add_captions.py         # Burn captions into video
├── export_formats.py       # Multi-format exporter
├── stickman_short_colab.ipynb  # Google Colab notebook
├── web/
│   ├── index.html
│   ├── main.js             # Three.js renderer
│   ├── story.js            # Original shot plan
│   ├── story_enhanced.js   # Enhanced: captions, title, credits, transitions
│   ├── roman.js            # Custom drawing (stickman, door, tree, mirror, etc.)
│   ├── toon.js             # Combined cast
│   ├── toonbase.js         # Base drawing library
│   ├── paint.js            # Texture generators
│   └── motion.js           # Animation helpers
└── .github/workflows/render.yml  # GitHub Actions CI/CD
```

## 🎨 Enhanced Features (story_enhanced.js)

- **Title Card** (4s before main video)
- **End Credits** (4s after)
- **29 Captions** synced to word-level timing
- **Transitions**: Iris wipe (title→hook), fade to black (end→credits)
- **Color Grading** per act (dawn→day→golden→cosmic)
- **Transition Effects** in fxAt()

## 🎵 Audio Versions

| File | Description |
|------|-------------|
| `audio.py` | Original: simple ambient + basic SFX |
| `audio_enhanced.py` | **3-act music** (dawn/day/cosmic) + **comprehensive SFX** (footsteps, magic reveal, cosmic chord, page turn, etc.) |

Run enhanced audio:
```bash
python3 audio_enhanced.py  # Creates mix_raw_enhanced.wav
```

## 📝 Add Captions

```bash
python3 add_captions.py  # Generates SRT + burns into video
```

Output: `out/stickman-short-captioned.mp4`

## 📱 Export Multiple Formats

```bash
python3 export_formats.py
```

Outputs:
- `stickman-short_hq.mp4` (1080x1920, CRF 17)
- `stickman-short_mobile.mp4` (720x1280, smaller)
- `stickman-short.webm` (VP9, transparency)
- `stickman-short_preview.gif` (5s, 480px)
- `stickman-short_square.mp4` (1080x1080, Instagram)
- `stickman-short_4k.mp4` (2160x3840, archive)
- `stickman-short_captioned.mp4` (with burned captions)
- `stickman-short_audio.m4a` (audio only)

## 🔄 GitHub Actions CI/CD

`.github/workflows/render.yml` auto-renders on push:
- Installs dependencies
- Renders stills for verification
- Full frame render
- Encodes MP4/WebM/GIF
- Uploads artifacts (30 days)
- Creates release on tag

## ⚙️ Technical Details

- **Resolution**: 1080x1920 (9:16 vertical)
- **Frame Rate**: 30 fps
- **Duration**: 42.67s (1280 frames) + 4s title + 4s credits = ~50.67s total
- **Style**: Hand-drawn stick figure cards in 3D inked world
- **Rendering**: Three.js + post-process ink outlines + DOF + color grade
- **Audio**: TTS voice (en-US-ChristopherNeural) + synthesized music/SFX at 50% voice level

## 🎯 Key Frame Timings (from phrases.json)

```
Frame 0     = 0.00s   "A tiny door hid..."
Frame 89    = 2.97s   "One small stick figure found it..."
Frame 173   = 5.77s   "backpack bouncing..."
Frame 231   = 7.70s   "The door was locked tight..."
Frame 378   = 12.60s  "They pushed and pulled..."
Frame 516   = 17.20s  "A squirrel tried its claws..."
Frame 670   = 22.33s  "Then the figure saw it..."
Frame 820   = 27.33s  "They knocked once..."
Frame 978   = 32.60s  "Inside waited not a room..."
Frame 1112  = 37.07s  "The figure smiled..."
Frame 1252  = 41.73s  Final hold
Frame 1280  = 42.67s  Credits start
```

## 🛠️ Troubleshooting

| Issue | Fix |
|-------|-----|
| Playwright fails | `npx playwright install --with-deps chromium` |
| Render crashes | Use `RESUME=1 WEB=web node render.mjs frames 0-1279` |
| Out of memory | Edit render.mjs: change `qual = '0.96'` to `'0.85'` |
| Audio missing | Run `python3 audio_enhanced.py` before finish.sh |
| Chromium missing libs | `apt-get install -y libatk1.0-0 libatk-bridge2.0-0 libcups2 libdrm2 libxkbcommon0 libxcomposite1 libxdamage1 libxfixes3 libxrandr2 libgbm1 libasound2 libpango-1.0-0 libcairo2 libatspi2.0-0` |

## 📜 License

MIT - Feel free to use, modify, and share.

---

**Created with** the cartoon-short-kit pipeline (2D bean-head cards in 3D inked world)