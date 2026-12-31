"""Simulations for two internship notes: the pulse spectrogram, and heart rate against heart-rate variability.

Everything here is synthetic. Nothing comes from the internship's code, data or results.

Run:  python3 sims_notes.py            writes data/notes_sims.json
      python3 sims_notes.py --figure   also draws static/img/spectrogram-windows.png
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import signal

HERE = Path(__file__).parent
rng = np.random.default_rng(7)
out = {}

# ---------------------------------------------------------------- 1. one pulse wave, three window lengths
fs, dur = 30, 120                                                  # frames per second, seconds
t = np.arange(0, dur, 1 / fs)
hr = np.interp(t, [0, 40, 70, 120], [66, 66, 96, 96])              # beats per minute: steady, a 30 s rise, steady
phase = 2 * np.pi * np.cumsum(hr / 60) / fs
pulse = np.sin(phase) + 0.35 * np.sin(2 * phase) + rng.normal(0, 0.7, t.size)
burst = (t >= 88) & (t < 95)                                       # a 7 s movement: a slow, large swing
pulse[burst] += 2.5 * np.sin(2 * np.pi * 0.85 * t[burst]) + rng.normal(0, 1.0, burst.sum())

spec = {}
for win in (4, 10, 30):
    n = int(win * fs)
    f, tt, S = signal.spectrogram(pulse, fs=fs, window="hann", nperseg=n, noverlap=int(0.9 * n), nfft=4096, detrend="linear")
    band = (f >= 0.7) & (f <= 3.0)
    ridge = 60 * f[band][S[band].argmax(axis=0)]                   # strongest bin of each column, in beats per minute
    true = np.interp(tt, t, hr)
    err = np.abs(ridge - true)
    calm = (tt < 84) | (tt > 99)                                   # columns that hardly touch the movement
    move = (tt >= 88) & (tt <= 95)                                 # columns centred inside the movement
    spec[win] = dict(f=f[band], t=tt, S=S[band])
    out[f"spec|{win}"] = dict(resolution_bpm=60 / win, columns=int(tt.size), mae_all=float(err.mean()),
                              mae_steady=float(err[(tt < 38) | ((tt > 72) & calm)].mean()),
                              mae_rise=float(err[(tt >= 42) & (tt <= 68)].mean()))
    out[f"move|{win}"] = dict(columns=int(move.sum()), off_by_10=int((err[move] > 10).sum()), share_off_by_10=float(np.mean(err[move] > 10)),
                              median_ridge=float(np.median(ridge[move])), grid_bpm=60 * fs / 4096)
for ov in (0.5, 0.9):
    n = 10 * fs
    out[f"overlap|{ov}"] = int(signal.spectrogram(pulse, fs=fs, nperseg=n, noverlap=int(ov * n))[1].size)


# ---------------------------------------------------------------- 2. heart rate against RMSSD when beats are mistimed or missed
def rmssd(ibi):
    return float(np.sqrt(np.mean(np.diff(ibi) ** 2)))


def window(jitter=0.0, p_miss=0.0, p_extra=0.0, force_miss=False):
    """One window of 70 beats (about 60 s). Returns true and measured heart rate, RMSSD, SDNN and the count of wrong beats."""
    ibi = 857.0 + rng.normal(0, 35.0 / np.sqrt(2), 70)             # independent gaps, so the true RMSSD is 35 ms
    tb = np.cumsum(ibi)
    det = tb + rng.normal(0, jitter, tb.size)                      # timing error on every beat
    keep = rng.random(det.size) > p_miss                           # missed beats
    if force_miss:
        keep[:] = True
        keep[35] = False
    det = det[keep]
    extra = tb[:-1][rng.random(tb.size - 1) < p_extra] + 857 / 2   # extra beats, half a gap after a true one
    got = np.diff(np.sort(np.concatenate([det, extra])))
    return 60000 / ibi.mean(), 60000 / got.mean(), rmssd(ibi), rmssd(got), float(np.std(got, ddof=1)), int((~keep).sum() + extra.size)


CASES = {"exact": {}, "jitter15": dict(jitter=15), "one_missed": dict(force_miss=True), "noisy": dict(jitter=25, p_miss=0.03, p_extra=0.02)}
for name, kw in CASES.items():
    r = np.array([window(**kw) for _ in range(2000)])
    out[f"hrv|{name}"] = dict(hr_err_bpm=float(np.median(np.abs(r[:, 1] - r[:, 0]))), rmssd=float(np.median(r[:, 3])), sdnn=float(np.median(r[:, 4])),
                              rmssd_p90=float(np.percentile(r[:, 3], 90)), share_wrong_beats=float(np.mean(r[:, 5] > 0)),
                              share_over_200=float(np.mean(r[:, 3] > 200)))
out["one_missed_arith"] = float(np.sqrt((35 ** 2 * 66 + 2 * 857 ** 2) / 68))


# ---------------------------------------------------------------- 3. short recordings: RMSSD against SDNN
def series(seconds):
    """Beat times with a breathing rhythm (0.25 Hz), a slower rhythm (0.1 Hz) and a very slow drift (0.008 Hz)."""
    tb = [0.0]
    ph = rng.uniform(0, 2 * np.pi, 3)
    while tb[-1] < seconds:
        x = tb[-1]
        gap = (857 + 25 * np.sin(2 * np.pi * 0.25 * x + ph[0]) + 30 * np.sin(2 * np.pi * 0.1 * x + ph[1])
               + 40 * np.sin(2 * np.pi * 0.008 * x + ph[2]) + rng.normal(0, 10))
        tb.append(x + gap / 1000)
    return np.array(tb)


rows = []
for _ in range(500):
    tb = series(300)
    full = np.diff(tb) * 1000
    row = [rmssd(full), np.std(full, ddof=1)]
    for s in (30, 60):
        part = np.diff(tb[tb <= s]) * 1000
        row += [rmssd(part), np.std(part, ddof=1)]
    rows.append(row)
rows = np.array(rows)
out["short"] = dict(rmssd_full=float(np.median(rows[:, 0])), sdnn_full=float(np.median(rows[:, 1])),
                    rmssd_ratio_30=float(np.median(rows[:, 2] / rows[:, 0])), sdnn_ratio_30=float(np.median(rows[:, 3] / rows[:, 1])),
                    rmssd_ratio_60=float(np.median(rows[:, 4] / rows[:, 0])), sdnn_ratio_60=float(np.median(rows[:, 5] / rows[:, 1])))

if __name__ == "__main__":
    target = Path(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv else HERE / "data" / "notes_sims.json"
    target.write_text(json.dumps(out, indent=1))
    for k, v in out.items():
        print(k, v)

    if "--figure" in sys.argv:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        plt.rcParams.update({"font.size": 11, "axes.titlesize": 11, "axes.labelsize": 11, "xtick.labelsize": 9, "ytick.labelsize": 9,
                             "axes.titlelocation": "left", "axes.spines.top": False, "axes.spines.right": False,
                             "xtick.direction": "out", "ytick.direction": "out", "savefig.dpi": 400, "savefig.bbox": "tight"})
        fig, axs = plt.subplots(1, 3, figsize=(7.2, 3.4), sharey=True, layout="constrained")
        for ax, win in zip(axs, (4, 10, 30)):
            d = spec[win]
            db = 10 * np.log10(d["S"] / d["S"].max())              # decibels below the strongest bin of the panel
            im = ax.pcolormesh(d["t"], 60 * d["f"], db, vmin=-30, vmax=0, cmap="viridis", shading="auto", rasterized=True)
            ax.plot(t, hr, color="white", lw=1.2, ls=(0, (4, 3)))  # the true heart rate
            ax.set_title(f"{win} s window\nbins {60 // win} bpm apart")
            ax.set_xlabel("Time (s)")
            ax.set_ylim(42, 180)
            ax.set_xlim(0, 120)
            ax.set_xticks([0, 40, 80, 120])
        axs[0].set_ylabel("Frequency (beats per minute)")
        note = dict(color="white", fontsize=10, arrowprops=dict(arrowstyle="-", color="white", lw=0.8))
        axs[0].annotate("true heart rate", xy=(24, 67), xytext=(5, 112), **note)
        axs[1].annotate("movement", xy=(89, 51), xytext=(22, 47), va="center", **note)
        axs[2].annotate("second\nharmonic", xy=(30, 133), xytext=(50, 150), **note)
        cb = fig.colorbar(im, ax=axs, shrink=0.92, pad=0.015, ticks=[-30, -20, -10, 0])
        cb.set_label("Power (dB below the strongest bin)")
        fig.suptitle("Simulated pulse: a short window tracks change, a long one sharpens frequency", x=0.01, ha="left", fontsize=11)
        fig_path = Path(sys.argv[sys.argv.index("--figure-out") + 1]) if "--figure-out" in sys.argv else HERE / "static" / "img" / "spectrogram-windows.png"
        fig.savefig(fig_path)
        plt.close(fig)
        print("figure", fig_path)
