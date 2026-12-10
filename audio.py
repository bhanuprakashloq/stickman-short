"""Synthesized music bed + SFX for the stickman short, mixed under voice.mp3."""
import numpy as np, subprocess, wave

SR = 48000
DUR = 1280 / 30
N = int(DUR * SR)
rng = np.random.default_rng(42)
t_all = np.arange(N) / SR

def load_voice():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", "voice.mp3", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    v = np.frombuffer(raw, np.float32).copy()
    out = np.zeros(N, np.float32); out[:min(N, len(v))] = v[:N]; return out

def env(n, a=0.005, r=0.2, sus=None):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / r)
    return e

def lp(x, k):
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)): acc += k * (x[i] - acc); y[i] = acc
    return y

def lp_fast(x, cutoff):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (f / cutoff) ** 4); return np.fft.irfft(X, len(x)).astype(np.float32)

def hp_fast(x, cutoff):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 - 1 / (1 + (f / cutoff) ** 4); return np.fft.irfft(X, len(x)).astype(np.float32)

def place(buf, sig, t0, gain=1.0):
    i = int(t0 * SR); j = min(N, i + len(sig))
    if i < N and j > i: buf[i:j] += sig[: j - i] * gain

midi = lambda m: 440 * 2 ** ((m - 69) / 12)

# ---------------- music ----------------
music = np.zeros(N, np.float32)

# Simple, warm, mysterious theme
# Progression: Am - F - C - G
prog = [(57, [57, 60, 64]), (53, [53, 57, 60]), (60, [60, 64, 67]), (55, [55, 59, 62])]

def pluck(f, dur=0.35, bright=0.5):
    n = int(dur * SR); t = np.arange(n) / SR
    s = sum((bright ** k) * np.sin(2 * np.pi * f * (k + 1) * t) / (k + 1) for k in range(6))
    return (s * env(n, 0.003, dur * 0.35)).astype(np.float32)

def pad(fs, dur):
    n = int(dur * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for f in fs:
        ph = 2 * np.pi * f * t
        s += np.sin(ph) * 0.6 + np.sin(2 * ph) * 0.3 + np.sin(3 * ph) * 0.15
    a = np.minimum(1, t / 0.5) * np.minimum(1, (dur - t) / 0.5).clip(0)
    return lp_fast((s * a).astype(np.float32), 800) / len(fs)

def bell(f, dur=1.5):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 0.8)
    s += np.sin(2 * np.pi * f * 2.5 * t) * np.exp(-t * 2) * 0.3
    s += np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 4) * 0.1
    return s.astype(np.float32)

# Music structure: gentle ambient throughout
# 0-15s: mysterious dawn theme
bar = 0; tt = 0.0
PHASE1_END = 15.0
while tt < PHASE1_END:
    root, ch = prog[bar % 4]
    place(music, bell(midi(root), 4.0), tt, 0.06)
    for k, m in enumerate(ch):
        place(music, pluck(midi(m + 12), 1.5, 0.3), tt + k * 0.5, 0.04)
    if bar % 2 == 0:
        place(music, pad([midi(root - 12), midi(ch[1] - 12)], 6.0), tt, 0.03)
    bar += 1; tt += 6.0

# 15-30s: slightly warmer, golden hour
PHASE2_END = 30.0
tt = PHASE1_END
while tt < PHASE2_END:
    root, ch = prog[bar % 4]
    place(music, bell(midi(root + 12), 3.0), tt, 0.05)
    for k, m in enumerate(ch):
        place(music, pluck(midi(m + 24), 1.0, 0.2), tt + k * 0.4, 0.03)
    if bar % 2 == 0:
        place(music, pad([midi(root), midi(ch[1])], 5.0), tt, 0.02)
    bar += 1; tt += 5.0

# 30-end: cosmic, magical
PHASE3_END = DUR
tt = PHASE2_END
cosmic_prog = [(50, [50, 53, 57]), (58, [58, 62, 65]), (65, [65, 69, 72]), (55, [55, 59, 62])]
bar = 0
while tt < PHASE3_END:
    root, ch = cosmic_prog[bar % 4]
    place(music, bell(midi(root + 12), 4.0), tt, 0.07)
    for k, m in enumerate(ch):
        place(music, pluck(midi(m + 24), 1.5, 0.2), tt + k * 0.5, 0.04)
    place(music, pad([midi(root - 12), midi(ch[1] - 12)], 8.0), tt, 0.04)
    bar += 1; tt += 8.0

# Fade out music in last 3 seconds
i0 = int((DUR - 3) * SR)
if i0 < N:
    music[i0:] *= np.linspace(1, 0, N - i0) ** 4

# ---------------- sfx ----------------
sfx = np.zeros(N, np.float32)

def noise(d): return rng.standard_normal(int(d * SR)).astype(np.float32)

def thunk(f0=90, d=0.3):
    n = int(d * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f0 * t * (1 + 0.6 * np.exp(-t * 40))) * np.exp(-t * 14) + lp_fast(noise(d), 1200) * np.exp(-t * 30) * 0.5).astype(np.float32)

def rumble(d):
    n = int(d * SR); t = np.arange(n) / SR
    s = lp_fast(noise(d), 160) * 3 * np.minimum(1, t / 0.15) * np.exp(-t / (d * 0.45))
    return s.astype(np.float32)

def magical_chime(freq=1000, dur=0.5):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * freq * t) * np.exp(-t * 3)
    s += np.sin(2 * np.pi * freq * 2.5 * t) * np.exp(-t * 6) * 0.3
    return s.astype(np.float32)

def sparkle(dur=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.zeros(n)
    for k in range(8):
        f = rng.uniform(2000, 6000)
        tk = rng.uniform(0, dur * 0.8)
        i = int(tk * SR)
        e = np.exp(-(t - tk) * 15)
        e[t < tk] = 0
        s += np.sin(2 * np.pi * f * t) * e * rng.uniform(0.2, 0.5)
    return s.astype(np.float32)

def whoosh(d=0.5):
    n = int(d * SR); t = np.arange(n) / SR
    return (lp_fast(noise(d), 1500) * np.sin(np.pi * t / d) ** 2 * 0.6).astype(np.float32)

def wood_knock():
    n = int(0.4 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 150 * t) * np.exp(-t * 20) + lp_fast(noise(0.4), 200) * np.exp(-t * 30) * 0.5).astype(np.float32)

def door_creak(d=1.0):
    n = int(d * SR); t = np.arange(n) / SR
    f = 120 * (1 + 0.3 * np.sin(2 * np.pi * 1.5 * t / d))
    ph = np.cumsum(f) / SR
    pulses = (np.mod(ph, 1) < 0.08).astype(np.float32)
    s = lp_fast(pulses * (0.6 + 0.4 * rng.random(n).astype(np.float32)), 2200) * np.sin(np.pi * t / d)
    return hp_fast(s, 200) * 2.0

def leaf_rustle(d):
    n = int(d * SR); t = np.arange(n) / SR
    return (hp_fast(lp_fast(noise(d), 6000), 2500) * (0.3 + 0.3 * np.sin(2 * np.pi * 0.7 * t) ** 2) * np.minimum(1, t / 0.4) * np.minimum(1, (d - t) / 0.4)).astype(np.float32)

def wind_sing(d):
    n = int(d * SR); t = np.arange(n) / SR
    s = lp_fast(noise(d), 800) * 0.4 * np.sin(2 * np.pi * 0.3 * t)
    s += hp_fast(lp_fast(noise(d), 2000), 1000) * 0.15
    return s.astype(np.float32)

def mirror_hum(dur):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * 110 * t) * 0.5
    s += np.sin(2 * np.pi * 165 * t) * 0.3
    s += np.sin(2 * np.pi * 220 * t) * 0.2
    s = lp_fast(s.astype(np.float32), 300)
    return s * np.minimum(1, t / 1.0) * np.minimum(1, (dur - t) / 1.5).clip(0)

F = lambda f: f / 30

# Hook - mysterious atmosphere
place(sfx, wind_sing(5.0), F(0), 0.3)

# Found - footsteps
place(sfx, thunk(80, 0.2), F(89), 0.3)
place(sfx, thunk(85, 0.2), F(110), 0.25)

# Backpack - bounce
place(sfx, thunk(100, 0.15), F(173), 0.25)
place(sfx, thunk(100, 0.15), F(185), 0.25)

# Locked - magical chime on "no keyhole"
place(sfx, magical_chime(800, 0.8), F(263), 0.4)
place(sfx, magical_chime(600, 0.8), F(309), 0.4)
place(sfx, magical_chime(400, 0.8), F(338), 0.4)
place(sfx, thunk(60, 0.3), F(364), 0.5)

# Push - effort sounds
place(sfx, thunk(70, 0.3), F(407), 0.4)
place(sfx, rumble(0.5), F(420), 0.3)
place(sfx, door_creak(1.5), F(450), 0.5)

# Wood holds fast - thud
place(sfx, thunk(50, 0.4), F(478), 0.6)

# Animals - squirrel, bird, wind
place(sfx, thunk(120, 0.2), F(544), 0.3)  # squirrel claws
place(sfx, magical_chime(1500, 0.3), F(596), 0.3)  # bird peck
place(sfx, wind_sing(2.0), F(628), 0.4)  # wind sings

# Realization - magical chime
place(sfx, magical_chime(500, 1.0), F(698), 0.5)
place(sfx, magical_chime(700, 0.8), F(742), 0.4)
place(sfx, magical_chime(900, 1.0), F(788), 0.5)

# Knock - wood knock
place(sfx, wood_knock(), F(849), 0.6)
place(sfx, wood_knock(), F(880), 0.4)

# Door swings - creak
place(sfx, door_creak(2.0), F(907), 0.6)
place(sfx, sparkle(2.0), F(920), 0.5)  # magical glow

# Mirror - cosmic hum
place(sfx, mirror_hum(5.0), F(978), 0.4)
place(sfx, sparkle(4.0), F(1006), 0.5)
place(sfx, magical_chime(1200, 1.5), F(1060), 0.6)

# Leaves - gentle wind, footsteps fading
place(sfx, wind_sing(3.0), F(1112), 0.3)
place(sfx, thunk(90, 0.2), F(1203), 0.25)
place(sfx, thunk(90, 0.2), F(1215), 0.2)
place(sfx, thunk(90, 0.2), F(1227), 0.15)

# Final hold - fading cosmic ambience
place(sfx, mirror_hum(DUR - F(1252)), F(1252), 0.15)

voice = load_voice()
# duck the bed under the voice (envelope follower)
ve = np.abs(voice); k = int(0.05 * SR)
ve = np.convolve(ve, np.ones(k) / k, "same"); duck = 1 - 0.5 * np.clip(ve / (ve.max() * 0.25), 0, 1)
mix = voice + music * duck * 1.5 + sfx * 0.6
mix = np.tanh(mix * 0.95) / np.tanh(0.95)
fade = int(0.04 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open("mix_raw.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", len(pcm) / SR)