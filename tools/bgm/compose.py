# 세 곡 작곡: 천하(지도), 출진(전투), 일기토
import sys, numpy as np
from synth import *
from scipy.io import wavfile

def play_line(mx, inst, line, t0, beat, pan=0, gain=1.0, legato=1.0, **kw):
    t = t0; prev = None
    for m, d in line:
        if m is not None:
            if inst in (flute, erhu, horn): x = inst(m, d * beat * legato, prev=prev, **kw)
            else: x = inst(m, d * beat * legato, **kw)
            mx.add(x, t, pan, gain)
            prev = m
        else: prev = None
        t += d * beat
    return t

def save(name, out):
    wavfile.write(f'/tmp/bgm/{name}.wav', SR, (out.T * 32767).astype(np.int16))
    print(name, out.shape[1] / SR, 's')

# ===================== 1. 천하 (지도 화면) =====================
def cheonha():
    bpm = 76; B = 60 / bpm; bar = 4 * B; bars = 24
    mx = Mix(bars * bar)
    # 화음 근음 (D 단조 오음계 기반)
    CH = [50, 50, 46, 48, 50, 53, 55, 57,   # A
          50, 50, 46, 48, 50, 53, 55, 57,   # A'
          46, 48, 50, 50, 46, 48, 45, 45]   # B
    for i, r in enumerate(CH):
        t = i * bar
        # 낮은 현악 (근음+5도)
        mx.add(strings(r - 12, bar * 1.02, 0.9), t, -0.15)
        mx.add(strings(r - 5, bar * 1.02, 0.55), t, 0.2)
        # 쟁 아르페지오 (8분음표, 오음계에 맞춤)
        pat = [0, 7, 12, 15, 19, 15, 12, 7] if i % 2 == 0 else [0, 7, 12, 14, 17, 19, 14, 12]
        for k, iv in enumerate(pat):
            m = snap(r + iv)
            v = (0.95 if k == 0 else 0.62) * (0.75 if i < 2 else 1.0)
            mx.add(pluck(m, B * 0.5, v, bright=0.72), t + k * B / 2 + rng.uniform(0, 0.008), -0.35 + 0.1 * (k % 3))
        # 북: 1·3박 (도입 두 마디는 쉼)
        if i >= 2:
            mx.add(frame(0.85), t, 0.0); mx.add(frame(0.5), t + 2 * B, 0.05)
            if i % 4 == 3: mx.add(frame(0.4), t + 3.5 * B, 0.1)
        if i % 8 == 0: mx.add(bell(86, 0.9), t, 0.4)
        # 단락 시작마다 쟁 글리산도
        if i in (8, 16):
            for k, m in enumerate([62, 64, 65, 67, 69, 72, 74, 77, 79, 81]):
                mx.add(pluck(snap(m), 0.4, 0.45, 0.8), t - 0.5 + k * 0.045, 0.3)
    # 피리 선율
    A = fit([(None, 8), (74, 1.5), (77, .5), (79, 2), (77, 1), (74, 1), (72, 3), (69, 1),
             (74, 2), (72, 1), (69, 1), (67, 2), (69, 2), (72, 1.5), (74, .5), (72, 1), (69, 1), (74, 2)], 32)
    A2 = fit([(81, 2), (79, 1), (77, 1), (79, 3), (77, 1), (74, 2), (77, 1), (79, 1), (81, 4),
              (84, 1.5), (81, .5), (79, 1), (77, 1), (79, 2), (77, 1), (74, 1), (72, 1), (74, 1), (77, 1), (79, 1), (74, 4)], 32)
    Bm = fit([(69, 3), (72, 1), (74, 2), (72, 2), (70, 3), (69, 1), (67, 4), (65, 2), (67, 1), (69, 1), (72, 2), (74, 2), (69, 4), (74, 4)], 32)
    play_line(mx, flute, A, 0, B, 0.1, 1.0, 0.98)
    play_line(mx, flute, A2, 8 * bar, B, 0.1, 1.0, 0.98)
    play_line(mx, erhu, [(m - 12 if m else None, d) for m, d in Bm], 16 * bar, B, -0.1, 0.9, 1.0)
    play_line(mx, flute, [(None, 16)] + [(m, d) for m, d in Bm][-4:], 16 * bar, B, 0.25, 0.5, 0.98)
    return mx.render(wet=0.26, rt=2.8)

# ===================== 2. 출진 (전투 화면) =====================
def chuljin():
    bpm = 120; B = 60 / bpm; bar = 4 * B; bars = 32
    mx = Mix(bars * bar, tail=4)
    CH = [38, 38, 34, 36, 38, 38, 34, 33] * 4
    for i, r in enumerate(CH):
        t = i * bar
        # 저음 현악 반복음 (8분음표)
        for k in range(8):
            m = r + (12 if k in (2, 6) else 0) + (3 if k == 5 else 0)
            mx.add(stacc(m, B * 0.45, 0.95 if k % 2 == 0 else 0.7), t + k * B / 2, -0.2)
            mx.add(stacc(m + 12, B * 0.45, 0.45), t + k * B / 2, 0.25)
        # 큰북 리듬 (16분음표 위치)
        for pos, big, v in [(0, 1, 1.0), (6, 1, .7), (8, 1, .9), (11, 0, .7), (14, 0, .8)]:
            mx.add(taiko(v, bool(big)), t + pos * B / 4, -0.05 + 0.1 * (pos % 2))
        if i % 4 == 3:
            for pos in (12, 13, 14, 15): mx.add(taiko(0.55 + 0.1 * (pos - 12), False), t + pos * B / 4, 0.15)
        mx.add(rim(0.6), t + B, 0.3); mx.add(rim(0.6), t + 3 * B, 0.3)
        if i % 8 == 0: mx.add(cymbal(1.0), t, 0.0)
        # 긴 현악 화음
        mx.add(strings(r + 12, bar, 0.7), t, 0.1); mx.add(strings(r + 19, bar, 0.45), t, -0.1)
    H1 = fit([(62, 1), (69, 2), (67, .5), (65, .5), (67, 2), (65, 1), (64, 1), (62, 4),
              (65, 1), (69, 2), (72, 1), (74, 3), (72, .5), (70, .5), (69, 4),
              (69, 1.5), (70, .5), (72, 2), (74, 2), (69, 2)], 32)
    H2 = fit([(74, 2), (72, 1), (70, 1), (69, 3), (65, 1), (67, 2), (69, 1), (70, 1), (72, 4),
              (74, 1.5), (76, .5), (77, 2), (76, 1), (74, 1), (73, 2), (69, 2), (74, 6)], 32)
    for sec in (1, 3):
        play_line(mx, horn, H1, sec * 8 * bar, B, 0.15, 1.0, 0.95)
        play_line(mx, horn, [(m - 12, d) for m, d in H1], sec * 8 * bar, B, -0.25, 0.55, 0.95)
    play_line(mx, erhu, H2, 2 * 8 * bar, B, 0.2, 1.0, 1.0)
    return mx.render(wet=0.18, rt=2.0)

# ===================== 3. 일기토 =====================
def ilgito():
    bpm = 144; B = 60 / bpm; bar = 4 * B; bars = 24
    mx = Mix(bars * bar, tail=4)
    CH = [38, 38, 41, 40, 38, 38, 34, 33] * 3
    for i, r in enumerate(CH):
        t = i * bar
        for k in range(8):  # 뜯는 저음
            mx.add(pluck(r + (0, 12, 7, 12, 0, 12, 10, 12)[k], B * 0.45, 0.9, 0.6), t + k * B / 2, -0.25)
        for k in range(16):  # 몰아치는 북
            big = k in (0, 3, 6, 8, 10, 13)
            if big or k % 2 == 1:
                mx.add(taiko(0.95 if k in (0, 8) else 0.6, big), t + k * B / 4, -0.1 + 0.2 * (k % 2))
        mx.add(rim(0.7), t + B, 0.35); mx.add(rim(0.7), t + 3 * B, 0.35); mx.add(rim(0.4), t + 3.5 * B, 0.35)
        if i % 8 == 0: mx.add(cymbal(1.0, 2.0), t, 0.0)
        if i % 4 == 0: mx.add(strings(r + 24, bar * 4, 0.6), t, 0.0)
    E1 = fit([(74, .5), (77, .5), (79, 1), (81, 1.5), (79, .5), (77, 1), (74, 1), (72, 2),
              (74, .5), (72, .5), (69, 1), (67, 1), (69, 1), (72, 2), (74, 2),
              (81, .5), (84, .5), (86, 1), (84, .5), (81, .5), (79, 1), (77, 1), (79, 1), (81, 1),
              (79, .5), (77, .5), (74, 1), (77, 1), (74, 6)], 32)
    E2 = fit([(69, 1), (72, 1), (74, 2), (77, 1.5), (76, .5), (74, 1), (72, 1), (69, 4),
              (70, 1), (72, 1), (74, 1), (77, 1), (79, 2), (77, 1), (74, 1), (76, 4), (73, 2), (69, 2), (74, 4)], 32)
    play_line(mx, erhu, E1, 0 * bar + 8 * bar, B, 0.15, 1.05, 0.97)
    play_line(mx, erhu, E2, 16 * bar, B, 0.15, 1.05, 0.97)
    play_line(mx, flute, [(None, 0)] + E2, 16 * bar, B, -0.3, 0.35, 0.97)
    # 도입 8마디: 피리가 긴 음으로 긴장
    play_line(mx, flute, [(74, 8), (72, 8), (70, 8), (69, 8)], 0, B, 0.2, 0.7, 1.0)
    return mx.render(wet=0.17, rt=1.8)

if __name__ == '__main__':
    which = sys.argv[1:] or ['cheonha', 'chuljin', 'ilgito']
    for w in which: save(w, globals()[w]())
