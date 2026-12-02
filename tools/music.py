import numpy as np, wave, sys
SR = 44100; BPM = 112; DUR = float(sys.argv[2]) if len(sys.argv)>2 else 15.0
beat = 60 / BPM; n = int(SR * DUR); t = np.arange(n) / SR
out = np.zeros(n)

def add(sig, start):
    i = int(start * SR); j = min(n, i + len(sig))
    if i < n: out[i:j] += sig[:j - i]

def env(L, a=0.005, r=0.3):
    tt = np.arange(int(L * SR)) / SR
    return np.minimum(1, tt / a) * np.exp(-tt / r)

def kick():
    L = 0.35; tt = np.arange(int(L * SR)) / SR
    f = 50 + 90 * np.exp(-tt * 30)
    return 0.9 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9)
def hat():
    L = 0.06; return 0.12 * np.random.randn(int(L * SR)) * env(L, 0.001, 0.015)
def clap():
    L = 0.2; return 0.3 * np.random.randn(int(L * SR)) * env(L, 0.002, 0.05)
def note(f, L, vol, r=0.4, saw=False):
    tt = np.arange(int(L * SR)) / SR
    if saw:
        s = sum(np.sin(2 * np.pi * f * k * tt) / k for k in range(1, 7))
    else:
        s = np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)
    return vol * s * env(L, 0.01, r)

# progression Am - F - C - G (one bar each = 4 beats)
chords = [[220, 261.6, 329.6], [174.6, 220, 261.6], [196, 261.6, 329.6], [196, 246.9, 293.7]]
bass = [110, 87.3, 130.8, 98]
np.random.seed(1)
bar = 4 * beat; b = 0; s = 0.0
while s < DUR:
    c = chords[b % 4]
    for f in c: add(note(f, bar, 0.07, r=1.2, saw=True), s)
    for k in range(4):
        bt = s + k * beat
        if s >= 2 * bar or k % 2 == 0: add(kick(), bt)
        if k % 2 == 1 and s >= bar: add(clap(), bt)
        add(hat(), bt + beat / 2)
        add(note(bass[b % 4], beat * 0.9, 0.25, r=0.25), bt)
        # arpeggio
        if s >= bar:
            for q in range(2):
                add(note(c[(k * 2 + q) % 3] * 2, beat / 2, 0.06, r=0.12), bt + q * beat / 2)
    s += bar; b += 1

fade = np.ones(n); fo = int(1.5 * SR); fade[-fo:] = np.linspace(1, 0, fo)
fi = int(0.3 * SR); fade[:fi] = np.linspace(0, 1, fi)
out = np.tanh(out * 1.2) * fade
out = out / np.max(np.abs(out)) * 0.85
pcm = (np.repeat(out[:, None], 2, 1) * 32767).astype(np.int16)
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
