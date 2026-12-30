"""Small simulations for the rPPG articles. Synthetic data only. Run: python3 sims.py  ->  data/sims.json"""
import json
import numpy as np
from scipy.signal import find_peaks

rng = np.random.default_rng(7)
out = {}


def pulse(t, hr=75.0):
    ph = (t * hr / 60.0) % 1.0
    return np.exp(-((ph - 0.2) / 0.085) ** 2) + 0.36 * np.exp(-((ph - 0.5) / 0.12) ** 2)


# 1. What the camera sees: a large steady level, slow lighting drift, and a pulse of about 1%.
t = np.arange(0, 10, 1 / 30)
dc = 150 + 4 * np.sin(2 * np.pi * t / 9.0)
raw = dc * (1 + 0.01 * (pulse(t, 72) - 0.4)) + rng.normal(0, 0.15, t.size)
win = 45
base = np.convolve(np.pad(raw, win // 2, mode="edge"), np.ones(win) / win, mode="valid")[: t.size]
norm = raw / base - 1
out["dcac"] = {"t": t.round(3).tolist(), "raw": raw.round(2).tolist(), "norm": (100 * norm).round(3).tolist(),
               "raw_min": float(raw.min()), "raw_max": float(raw.max())}

# 2. Two clocks: sensor at 64 Hz for 60 s; camera at 35 fps that starts 0.9 s late and stops 0.5 s early.
ts = np.arange(0, 60, 1 / 64)
ppg = pulse(ts) + rng.normal(0, 0.02, ts.size)
tf = np.arange(0.9, 59.5, 1 / 35)
truth = pulse(tf)
by_time = np.interp(tf, ts, ppg)
by_index = np.interp(np.linspace(0, ts.size - 1, tf.size), np.arange(ts.size), ppg)
off = np.linspace(0, 60 - 1 / 64, tf.size) - tf          # time error of the stretched label, per frame
seg = slice(0, 35 * 4)
out["align"] = {"r_time": float(np.corrcoef(truth, by_time)[0, 1]), "r_index": float(np.corrcoef(truth, by_index)[0, 1]),
                "off_start": float(off[0]), "off_end": float(off[-1]), "n_frames": int(tf.size), "n_samples": int(ts.size),
                "t": tf[seg].round(3).tolist(), "truth": truth[seg].round(3).tolist(), "index": by_index[seg].round(3).tolist(),
                "time": by_time[seg].round(3).tolist()}

# 3. Frame rate and heart-rate variability: beat times are read from samples, so they snap to the sampling grid.
def rmssd(beats):
    rr = np.diff(beats) * 1000
    return float(np.sqrt(np.mean(np.diff(rr) ** 2)))


def trial(true_rmssd, fps, refine):
    n = 400
    rr = 0.85 + rng.normal(0, true_rmssd / 1000 / np.sqrt(2), n)  # successive differences then have the wanted RMSSD
    beats = 1.0 + np.cumsum(rr)
    tt = np.arange(0, beats[-1] + 1, 1 / fps)
    x = np.zeros_like(tt)
    for b in beats:
        lo, hi = np.searchsorted(tt, b - 0.4), np.searchsorted(tt, b + 0.4)
        x[lo:hi] += np.exp(-((tt[lo:hi] - b) / 0.07) ** 2)
    x += rng.normal(0, 0.01, x.size)
    idx, _ = find_peaks(x, height=0.5, distance=int(0.4 * fps))   # one peak per beat
    est = tt[idx].astype(float)
    if refine:                                                    # three-point parabola through the top samples
        a, b_, c = x[idx - 1], x[idx], x[idx + 1]
        est = est + 0.5 * (a - c) / (a - 2 * b_ + c) / fps
    return rmssd(beats), rmssd(est)


res = {}
for true in (20, 40):
    for fps in (30, 60, 120, 250):
        for refine in (False, True):
            r = np.array([trial(true, fps, refine) for _ in range(40)])
            res[f"{true}|{fps}|{'parabola' if refine else 'grid'}"] = {"true": float(r[:, 0].mean()), "measured": float(r[:, 1].mean())}
out["hrv"] = res

# 4. Pooling: public sizes of the three datasets.
out["pool"] = {"recordings": {"MCD-rPPG": 3600, "UBFC-Phys": 168, "UBFC-rPPG": 50}, "subjects": {"MCD-rPPG": 600, "UBFC-Phys": 56, "UBFC-rPPG": 50}}
json.dump(out, open("data/sims.json", "w"))
print(json.dumps({k: v for k, v in out["align"].items() if not isinstance(v, list)}, indent=1))
print(json.dumps(out["hrv"], indent=1))
print(out["dcac"]["raw_min"], out["dcac"]["raw_max"], min(out["dcac"]["norm"]), max(out["dcac"]["norm"]))
