# Eastern Overlord 배경음악 합성기 (직접 작곡, 외부 음원 없음)
import numpy as np
from scipy.signal import fftconvolve, butter, sosfilt

SR = 32000
rng = np.random.default_rng(194)

def mtof(m): return 440.0 * 2 ** ((m - 69) / 12)

def env_adsr(n, a, d, s, r, sr=SR):
    t = np.arange(n) / sr
    e = np.ones(n) * s
    ai = int(a * sr); di = int(d * sr); ri = int(r * sr)
    if ai > 0: e[:ai] = np.linspace(0, 1, ai, endpoint=False)
    if di > 0: e[ai:ai + di] = np.linspace(1, s, min(di, max(0, n - ai)) if n - ai < di else di, endpoint=False)[:max(0, min(di, n - ai))]
    if ri > 0 and n > ri: e[-ri:] *= np.linspace(1, 0, ri)
    return e

def lp(x, fc, order=2):
    sos = butter(order, min(fc, SR / 2 - 100) / (SR / 2), 'low', output='sos'); return sosfilt(sos, x)
def hp(x, fc, order=2):
    sos = butter(order, fc / (SR / 2), 'high', output='sos'); return sosfilt(sos, x)
def bp(x, lo, hi, order=2):
    sos = butter(order, [lo / (SR / 2), min(hi, SR / 2 - 100) / (SR / 2)], 'band', output='sos'); return sosfilt(sos, x)

def osc_harm(freq_t, amps, phase0=0.0):
    """freq_t: 주파수 배열(시간에 따라), amps: 배음 진폭 리스트"""
    ph = 2 * np.pi * np.cumsum(freq_t) / SR + phase0
    out = np.zeros_like(freq_t)
    for k, a in enumerate(amps, 1):
        if a == 0: continue
        mask = (freq_t * k) < SR / 2 - 200
        out += a * np.sin(ph * k) * mask
    return out

# ---------- 악기 ----------
def pluck(m, dur, vel=1.0, bright=1.0):
    """쟁·가야금 느낌의 뜯는 현"""
    f = mtof(m); n = int((dur + 1.6) * SR); t = np.arange(n) / SR
    out = np.zeros(n)
    for k in range(1, 16):
        fk = f * k * (1 + 0.0006 * k * k)
        if fk > SR / 2 - 500: break
        a = (1 / k ** 1.05) * (bright ** (k - 1) if k > 1 else 1)
        dec = 1.1 + 0.55 * k + f / 400
        out += a * np.exp(-t * dec) * np.sin(2 * np.pi * fk * t + rng.uniform(0, 6.28))
    # 손톱 소리
    nz = rng.standard_normal(int(0.012 * SR)) * np.exp(-np.arange(int(0.012 * SR)) / (0.003 * SR))
    out[:len(nz)] += 0.25 * hp(nz, 2500)
    att = np.minimum(1, t / 0.002)
    return out * att * vel * 0.32

def flute(m, dur, vel=1.0, prev=None, vib=0.006):
    """대금·피리 느낌의 관악기 (부드러운 미끄러짐과 지연 비브라토)"""
    n = int((dur + 0.25) * SR); t = np.arange(n) / SR
    f = np.full(n, mtof(m))
    if prev is not None:
        g = int(0.07 * SR); f[:g] = np.geomspace(mtof(prev), mtof(m), g)
    vd = np.clip((t - 0.22) / 0.4, 0, 1) * vib
    f = f * (1 + vd * np.sin(2 * np.pi * 5.2 * t))
    tone = osc_harm(f, [1, 0.32, 0.12, 0.05, 0.02])
    br = bp(rng.standard_normal(n), 1800, 6500) * 0.05
    e = env_adsr(n, 0.07, 0.15, 0.82, 0.22)
    # 숨결 강세
    e *= 1 + 0.12 * np.exp(-t / 0.12)
    return (tone + br) * e * vel * 0.30

def erhu(m, dur, vel=1.0, prev=None):
    """얼후·해금 느낌의 찰현악기"""
    n = int((dur + 0.18) * SR); t = np.arange(n) / SR
    f = np.full(n, mtof(m))
    if prev is not None:
        g = int(0.09 * SR); f[:g] = mtof(prev) + (mtof(m) - mtof(prev)) * (1 - np.exp(-np.linspace(0, 5, g)))
    vd = np.clip((t - 0.12) / 0.25, 0, 1) * 0.011
    f = f * (1 + vd * np.sin(2 * np.pi * 6.3 * t))
    amps = [1 / k ** 1.25 for k in range(1, 22)]
    tone = osc_harm(f, amps)
    tone = bp(tone, 250, 4200)
    bow = bp(rng.standard_normal(n), 1500, 5000) * 0.03
    e = env_adsr(n, 0.05, 0.1, 0.85, 0.16)
    return (tone + bow) * e * vel * 0.26

def strings(m, dur, vel=1.0):
    """낮은 현악 화음 (여러 대가 살짝 어긋나게)"""
    n = int((dur + 0.8) * SR); t = np.arange(n) / SR
    out = np.zeros(n)
    for det in (-0.12, 0.0, 0.11):
        f = np.full(n, mtof(m + det)) * (1 + 0.003 * np.sin(2 * np.pi * (4.6 + det) * t + rng.uniform(0, 6)))
        out += osc_harm(f, [1 / k ** 1.5 for k in range(1, 14)], rng.uniform(0, 6))
    out = lp(out, 1800)
    e = env_adsr(n, 0.45, 0.3, 0.9, 0.7)
    return out * e * vel * 0.10

def stacc(m, dur, vel=1.0):
    """짧게 끊는 저음 현악 (전투 반복음)"""
    n = int((dur + 0.2) * SR); t = np.arange(n) / SR
    f = np.full(n, mtof(m))
    out = osc_harm(f, [1 / k ** 1.2 for k in range(1, 16)]) + 0.6 * osc_harm(f * 1.004, [1 / k ** 1.2 for k in range(1, 16)])
    out = lp(out, 1400)
    e = env_adsr(n, 0.008, 0.08, 0.5, 0.08) * np.exp(-t * 3)
    return out * e * vel * 0.16

def horn(m, dur, vel=1.0, prev=None):
    """금관 (나각·태평소 느낌을 섞은 영웅적인 선율)"""
    n = int((dur + 0.2) * SR); t = np.arange(n) / SR
    f = np.full(n, mtof(m))
    if prev is not None:
        g = int(0.05 * SR); f[:g] = np.geomspace(mtof(prev), mtof(m), g)
    f = f * (1 + np.clip((t - 0.3) / 0.4, 0, 1) * 0.005 * np.sin(2 * np.pi * 5 * t))
    e = env_adsr(n, 0.06, 0.2, 0.8, 0.18)
    tone = np.zeros(n)
    for k in range(1, 18):
        a = 1 / k ** 1.0
        bright = np.clip(e * 1.2, 0, 1) ** (0.3 * k)
        tone += a * bright * np.sin(2 * np.pi * np.cumsum(f * k) / SR) * ((f * k) < SR / 2 - 300)
    tone = lp(tone, 3200)
    return tone * e * vel * 0.13

def taiko(vel=1.0, big=True):
    n = int(1.2 * SR); t = np.arange(n) / SR
    f0, f1 = (95, 50) if big else (180, 110)
    f = f1 + (f0 - f1) * np.exp(-t / 0.06)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / (0.42 if big else 0.18))
    head = lp(rng.standard_normal(n), 900) * np.exp(-t / 0.03) * 0.6
    return (body + head) * vel * (0.85 if big else 0.45)

def frame(vel=1.0):
    n = int(0.6 * SR); t = np.arange(n) / SR
    f = 120 + 70 * np.exp(-t / 0.03)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.22)
    sl = bp(rng.standard_normal(n), 600, 3000) * np.exp(-t / 0.04) * 0.25
    return (body + sl) * vel * 0.33

def rim(vel=1.0):
    n = int(0.15 * SR); t = np.arange(n) / SR
    return bp(rng.standard_normal(n), 1800, 6000) * np.exp(-t / 0.012) * vel * 0.32

def cymbal(vel=1.0, dur=2.6):
    n = int(dur * SR); t = np.arange(n) / SR
    x = hp(rng.standard_normal(n), 3500)
    return x * np.exp(-t / (dur / 3.2)) * np.minimum(1, t / 0.004) * vel * 0.18

def bell(m, vel=1.0):
    n = int(3.0 * SR); t = np.arange(n) / SR; f = mtof(m)
    out = sum(a * np.exp(-t * d) * np.sin(2 * np.pi * f * r * t) for r, a, d in [(1, 1, 1.0), (2.76, .5, 2.2), (5.4, .25, 4), (8.9, .12, 6)])
    return out * vel * 0.10

# ---------- 믹서 ----------
class Mix:
    def __init__(self, seconds, tail=5.0):
        self.L = int(seconds * SR); self.buf = np.zeros((2, self.L + int(tail * SR))); self.seconds = seconds
    def add(self, x, at, pan=0.0, gain=1.0):
        i = int(at * SR)
        if i >= self.buf.shape[1]: return
        x = x[: self.buf.shape[1] - i]
        l = np.cos((pan + 1) * np.pi / 4); r = np.sin((pan + 1) * np.pi / 4)
        self.buf[0, i:i + len(x)] += x * l * gain * 1.414
        self.buf[1, i:i + len(x)] += x * r * gain * 1.414
    def render(self, wet=0.22, rt=2.4):
        n = int(rt * SR); t = np.arange(n) / SR
        irs = []
        for ch in range(2):
            ir = rng.standard_normal(n) * np.exp(-t * 6.9 / rt)
            ir = lp(ir, 5000); ir[: int(0.015 * SR)] = 0; ir /= np.sqrt(np.sum(ir ** 2))
            irs.append(ir)
        dry = self.buf
        wetb = np.stack([fftconvolve(dry[c], irs[c])[: dry.shape[1]] for c in range(2)])
        y = dry + wet * wetb * 2.2
        # 끊김 없는 반복: 끝에 넘친 잔향을 앞으로 감는다
        out = y[:, : self.L].copy()
        over = y[:, self.L:]
        out[:, : over.shape[1]] += over
        # 저역 정리 + 부드러운 리미터
        out = np.stack([hp(out[c], 35) for c in range(2)])
        pk = np.max(np.abs(out)); out = out / pk * 0.98
        out = np.tanh(out * 1.25) / np.tanh(1.25) * 0.89
        return out

def fit(phrase, beats):
    s = sum(d for _, d in phrase)
    assert abs(s - beats) < 1e-6, (s, beats)
    return phrase

PENT = {2, 5, 7, 9, 0}  # D 단조 오음계 (D F G A C)
def snap(m):
    for d in (0, 1, -1, 2, -2):
        if (m + d) % 12 in PENT: return m + d
    return m
