"""Tạo nhạc nền hộp nhạc (tự tổng hợp, không dùng nhạc có bản quyền).
0–54s: giai điệu hộp nhạc nhẹ nhàng; 54s–hết: giai điệu "Happy Birthday" (thuộc phạm vi công cộng).
Dùng: python3 nhac.py <tổng số giây>"""
import sys, wave, os
import numpy as np

SR = 44100
TOTAL = float(sys.argv[1]) if len(sys.argv) > 1 else 66.0
N = int(SR * (TOTAL + 0.5))
L = np.zeros(N); Rch = np.zeros(N)
NOTE = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}

def hz(n):
    name, octv = n[:-1], int(n[-1])
    return 440 * 2 ** ((NOTE[name] + 12 * (octv + 1) - 69) / 12)

def add(sig, t, pan=0.5, gain=1.0):
    i = int(t * SR); j = min(N, i + len(sig))
    if i >= N: return
    L[i:j] += sig[:j - i] * gain * (1 - pan) * 2 ** .5 * .7
    Rch[i:j] += sig[:j - i] * gain * pan * 2 ** .5 * .7

def musicbox(f, dur=2.2):
    t = np.arange(int(SR * dur)) / SR
    s = (np.sin(2*np.pi*f*t) + .35*np.sin(2*np.pi*2*f*t)*np.exp(-t*6) + .15*np.sin(2*np.pi*3.01*f*t)*np.exp(-t*9)
         + .08*np.sin(2*np.pi*5.4*f*t)*np.exp(-t*14))
    env = np.exp(-t * 2.6) * np.minimum(1, t / .004)
    return s * env

def bell(f, dur=3.0):
    t = np.arange(int(SR * dur)) / SR
    s = np.sin(2*np.pi*f*t) + .5*np.sin(2*np.pi*2.76*f*t)*np.exp(-t*3) + .3*np.sin(2*np.pi*5.4*f*t)*np.exp(-t*6)
    return s * np.exp(-t * 1.8) * np.minimum(1, t / .003)

def pad(freqs, dur):
    t = np.arange(int(SR * dur)) / SR
    s = sum(np.sin(2*np.pi*f*t) + .5*np.sin(2*np.pi*f*1.003*t) + .25*np.sin(2*np.pi*2*f*t) for f in freqs)
    env = np.minimum(1, t / .8) * np.minimum(1, (dur - t) / .8)
    return s * env / len(freqs)

CH = {'C': ['C3', 'E3', 'G3'], 'G': ['G2', 'B2', 'D3'], 'Am': ['A2', 'C3', 'E3'], 'F': ['F2', 'A2', 'C3'],
      'Em': ['E2', 'G2', 'B2'], 'Dm': ['D3', 'F3', 'A3']}
ARP = {'C': ['C4', 'E4', 'G4', 'C5', 'E5', 'C5', 'G4', 'E4'], 'G': ['G3', 'B3', 'D4', 'G4', 'B4', 'G4', 'D4', 'B3'],
       'Am': ['A3', 'C4', 'E4', 'A4', 'C5', 'A4', 'E4', 'C4'], 'F': ['F3', 'A3', 'C4', 'F4', 'A4', 'F4', 'C4', 'A3'],
       'Em': ['E3', 'G3', 'B3', 'E4', 'G4', 'E4', 'B3', 'G3'], 'Dm': ['D4', 'F4', 'A4', 'D5', 'F5', 'D5', 'A4', 'F4']}
TOP = {'C': ['E5', 'G5'], 'G': ['D5', 'B4'], 'Am': ['C5', 'E5'], 'F': ['A4', 'C5'], 'Em': ['B4', 'G4'], 'Dm': ['F5', 'D5']}

# Intro 0–6s: chuông lấp lánh
for k, n in enumerate(['G5', 'E5', 'C6', 'G5', 'E6', 'C6', 'G6']):
    add(bell(hz(n)), .25 + k * .38, pan=.3 + .4 * (k % 2), gain=.16)
add(pad([hz(x) for x in CH['C']], 6.3), 0, gain=.22)
add(bell(hz('C6')), 3.4, gain=.25); add(bell(hz('G6')), 3.4, gain=.12); add(bell(hz('E6')), 3.6, gain=.12)

# 6–54s: hộp nhạc, vòng hoà âm C–G–Am–F / F–G–Em–Am
prog = ['C', 'G', 'Am', 'F', 'F', 'G', 'C', 'C', 'Am', 'Em', 'F', 'C', 'Dm', 'G', 'C', 'G'] * 2
end_mb = TOTAL - 12
t = 6.0
for c in prog:
    if t >= end_mb: break
    dur = min(2.0, end_mb - t)
    add(pad([hz(x) for x in CH[c]], dur + .6), t, gain=.18)
    for k, n in enumerate(ARP[c]):
        if t + k * .25 < end_mb: add(musicbox(hz(n)), t + k * .25, pan=.35 + .3 * (k % 2), gain=.2)
    for k, n in enumerate(TOP[c]):
        add(musicbox(hz(n), 2.8), t + k * 1.0, pan=.55, gain=.13)
    t += 2.0

# Đoạn kết: Happy Birthday (giọng Đô trưởng)
B = .42; st = end_mb + .5
mel = [('G4', .75), ('G4', .25), ('A4', 1), ('G4', 1), ('C5', 1), ('B4', 2),
       ('G4', .75), ('G4', .25), ('A4', 1), ('G4', 1), ('D5', 1), ('C5', 2),
       ('G4', .75), ('G4', .25), ('G5', 1), ('E5', 1), ('C5', 1), ('B4', 1), ('A4', 2),
       ('F5', .75), ('F5', .25), ('E5', 1), ('C5', 1), ('D5', 1), ('C5', 3)]
bt = 0
for n, d in mel:
    add(musicbox(hz(n), 2.5), st + bt * B, gain=.32)
    add(bell(hz(n) * 2, 2.0), st + bt * B, pan=.7, gain=.05)
    bt += d
chords = [(0, 'C', 4), (4, 'G', 6), (10, 'C', 3), (13, 'C', 3), (16, 'F', 3), (19, 'F', 1), (20, 'C', 2), (22, 'G', 1), (23, 'C', 3.5)]
for b0, c, d in chords:
    add(pad([hz(x) for x in CH[c]], d * B + .8), st + b0 * B, gain=.26)
    for k in range(int(d)):
        add(musicbox(hz(CH[c][k % 3][:-1] + '3'), 1.5), st + (b0 + k) * B, pan=.3, gain=.12)
# lấp lánh cuối
for k, n in enumerate(['C6', 'E6', 'G6', 'C7']):
    add(bell(hz(n)), st + 26.2 * B + k * .12, pan=.2 + .2 * k, gain=.1)

# Vang (reverb đơn giản)
def reverb(x):
    y = x.copy()
    for d, g in [(.031, .35), (.047, .3), (.083, .25), (.119, .2), (.167, .15), (.233, .1)]:
        k = int(d * SR); y[k:] += x[:-k] * g
    return y
L2, R2 = reverb(L), reverb(Rch[::1])
R2 = reverb(np.roll(Rch, 37))
mx = max(np.abs(L2).max(), np.abs(R2).max())
fade = np.ones(N); fl = int(1.2 * SR); fade[-fl:] = np.linspace(1, 0, fl)
st_ = np.stack([L2, R2], 1) / mx * .85 * fade[:, None]
pcm = (st_ * 32767).astype(np.int16)
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'nhac-nen.wav')
with wave.open(out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('Đã tạo', out)
