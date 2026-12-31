"""Articles in the internship section: published papers, public datasets, and simulations from sims.py and sims_notes.py.

No article holds code, data or screens from the internship. One note (heart-rate-right-hrv-wrong) states two findings
from the internship in words, as Jason decided on 31 Dec 2026. Its numbers and charts are still public or simulated.
"""
import html
import json
from charts import bars, lines
from content_projects import P, H, UL, CALL, FIG

S = json.load(open("data/sims.json"))
N = json.load(open("data/notes_sims.json"))
M = True
hrv = S["hrv"]
al = S["align"]


def SRC(*xs):
    return '<h2 id="sources">Sources</h2><ul>' + "".join(f"<li>{x}</li>" for x in xs) + "</ul>"


SCOPE = '<p class="note">This note explains a public idea with synthetic data. It contains no code, data or results from my internship.</p>'

a1 = "".join([
    SCOPE,
    H("signal", "The signal is there, and it is tiny"),
    P("With each heartbeat, a little more blood reaches the small vessels of the skin. Blood absorbs light, so the skin reflects a little less. A finger clip in a hospital measures this with its own lamp. This is called photoplethysmography, or PPG.",
      "A camera can measure the same thing from a distance. Verkruysse and others showed in 2008 that an ordinary camera and daylight are enough, and that the green channel carries the strongest pulse. The method is called remote PPG, or rPPG."),
    H("parts", "A steady part and a pulse part"),
    P("Take all the skin pixels of one frame and average them. Do this for each frame, and you get one number per frame: a trace over time. This trace has two parts.",
      "The <strong>steady part</strong> is large. It comes from the skin tone, the lamp and the camera settings. The <strong>pulse part</strong> rides on top of it and is small.",
      "The first plot below is a simulated trace on the usual 0 to 255 scale. I set the pulse part to 1% of the steady part, which is the right order of size for a camera, and I added a slow change of the light."),
    lines("What the camera records: a simulated skin trace", [("Raw trace", S["dcac"]["t"], S["dcac"]["raw"], "a")], "Time, 0 to 10 seconds",
          "pixel level, from 145 to 155", note="Simulated. The slow wave is the light changing. The heartbeat is the fine ripple."),
    P("The heartbeat is in there, but the slow change of the light is larger than the beat."),
    H("remove", "Why the steady part must go"),
    P("To get the pulse, divide the trace by its own slow average and subtract 1. What is left is the relative change, and it no longer depends on how bright the scene is or how dark the skin is."),
    lines("The same trace after the steady part is removed", [("Normalised trace", S["dcac"]["t"], S["dcac"]["norm"], "a")], "Time, 0 to 10 seconds",
          "change in percent, from about -0.6% to 1.0%", note="Simulated. Twelve beats in ten seconds is 72 beats per minute."),
    P("Neural models for rPPG do the same thing in their own way. DeepPhys, for example, feeds the network the difference between two neighbouring frames divided by their sum. That is a normalised change, and the steady part cancels out."),
    H("take", "What I take from this"),
    CALL("In short",
         "A model for this task must work on a signal that is about one hundredth of its input.",
         "So anything that changes the input by more than that can hide the pulse: a head movement, a change of light, or video compression.",
         "Before any model, it helps to plot the normalised trace of one clip. If no beat is visible there, the problem is in the data and not in the network."),
    SRC("Verkruysse, Svaasand and Nelson (2008). Remote plethysmographic imaging using ambient light. <em>Optics Express</em>.",
        "Chen and McDuff (2018). DeepPhys: video-based physiological measurement using convolutional attention networks. <em>ECCV</em>.",
        "Wang, den Brinker, Stuijk and de Haan (2017). Algorithmic principles of remote PPG. <em>IEEE Transactions on Biomedical Engineering</em>."),
])

a2 = "".join([
    SCOPE,
    H("clocks", "Two clocks"),
    P("To train a model, each video frame needs a label: the value of the true pulse at that instant. The true pulse comes from a contact sensor, and the sensor has its own clock.",
      "The public UBFC-Phys dataset is a good example. Its videos have 35 frames per second, and its pulse signal comes from a wristband with a different sampling rate. The two recordings also do not have to start and stop at exactly the same instant."),
    H("shortcut", "The shortcut: match by index"),
    P("The simple way is to stretch one signal to the length of the other. If the sensor gave 3,840 samples and the video has 2,051 frames, resample the sensor signal to 2,051 points and pair them one by one.",
      "This is correct only if both recordings cover exactly the same span of time. If one starts late or stops early, every label moves."),
    H("simulation", "A simulation"),
    P("I simulated a sensor at 64 samples per second for 60 seconds, and a camera at 35 frames per second that starts 0.9 seconds late and stops 0.5 seconds early. The pulse is 75 beats per minute, so one beat lasts 0.8 seconds.",
      f"With index matching, the label of the first frame is 0.9 seconds too early, and the label of the last frame is {al['off_end']:.1f} seconds too late. That is more than half a beat at both ends."),
    lines("First four seconds: true pulse at each frame, and the label from index matching",
          [("True pulse at the frame times", al["t"], al["truth"], "n"), ("Label from index matching", al["t"], al["index"], "a")], "Time in seconds, 0.9 to 4.9",
          note="Simulated. The label peaks where the true pulse does not."),
    bars("Correlation between the label and the true pulse, over all 2,051 frames",
         [("Matched by index", max(al["r_index"], 0) * 100, f"{al['r_index']:.2f}", M), ("Matched by timestamp", al["r_time"] * 100, f"{al['r_time']:.2f}")], 100,
         head=("How the label was made", "Correlation"), note="Simulated. 1.00 means that the label follows the true pulse exactly."),
    H("fix", "The fix: match by time"),
    P("Give every frame and every sensor sample a time in seconds. Then read the sensor signal at the time of each frame."),
    '<pre tabindex="0"><code># both arrays are in seconds\nppg_on_frames = np.interp(frame_times, sensor_times, ppg)</code></pre>',
    P("This needs the real time of each frame, which is stored in the video file. A frame rate printed on the box is not enough, because consumer cameras do not hold their rate exactly."),
    H("take", "What I take from this"),
    CALL("In short",
         "A shifted label raises no error. Training still runs, and the model just learns less.",
         "So alignment needs its own test. Plot the label on top of a simple colour trace from the same clip, and look at the peaks.",
         "Timestamps cost one extra read of the video file. They remove a whole class of silent errors."),
    SRC("Meziati Sabour, Benezeth, De Oliveira, Chappé and Yang (2021). UBFC-Phys: a multimodal database for psychophysiological studies of social stress. <em>IEEE Transactions on Affective Computing</em>.",
        "Liu, Narayanswamy, Paruchuri, Zhang, Tang, Zhang, Sengupta, Patel, Wang and McDuff (2023). rPPG-Toolbox: deep remote PPG toolbox. <em>NeurIPS Datasets and Benchmarks</em>."),
])


def _h(k):
    return hrv[k]["measured"]


a3 = "".join([
    SCOPE,
    H("two", "Two different questions"),
    P("<strong>Heart rate</strong> is an average: how many beats in a minute. A small error in the time of one beat hardly changes it.",
      "<strong>Heart-rate variability</strong> asks how much the gap between beats changes from one beat to the next. A common measure is RMSSD: take the gaps between beats, take the difference between each gap and the next, and compute the root mean square. At rest it is often a few tens of milliseconds."),
    H("frame", "A frame is 33 milliseconds"),
    P("At 30 frames per second, one frame lasts 33.3 ms. If the time of a beat is the frame with the highest value, that time can be wrong by up to half a frame, which is 16.7 ms. That is as large as the thing we want to measure."),
    H("arithmetic", "The arithmetic"),
    UL("An error spread evenly over one frame has a standard deviation of 33.3 / √12 = 9.6 ms.",
       "Each term of RMSSD uses three beat times, with weights 1, -2 and 1. So its error has a standard deviation of √6 × 9.6 = 23.6 ms.",
       "Errors add in squares. A true RMSSD of 20 ms becomes √(20² + 23.6²) = 31 ms."),
    P("So the sampling grid alone can inflate a variability of 20 ms by about half."),
    H("simulation", "A simulation"),
    P("I simulated beats with a true RMSSD of 20 ms, drew a clean pulse wave from them with a little noise, sampled it at four frame rates, and read each beat time from the highest sample."),
    bars("Measured RMSSD when the true value is 20 ms",
         [("True value", 20, "20.0 ms", M), ("30 frames per second", _h("20|30|grid"), f"{_h('20|30|grid'):.1f} ms"), ("60 frames per second", _h("20|60|grid"), f"{_h('20|60|grid'):.1f} ms"),
          ("120 frames per second", _h("20|120|grid"), f"{_h('20|120|grid'):.1f} ms"), ("250 samples per second", _h("20|250|grid"), f"{_h('20|250|grid'):.1f} ms"),
          ("30 frames per second, with a parabola fit", _h("20|30|parabola"), f"{_h('20|30|parabola'):.1f} ms")], 40, head=("How the beat times were read", "Measured RMSSD"),
         note="Simulated, average of 40 runs of 400 beats each. The small excess at high rates comes from the noise I added, not from the sampling."),
    P(f"The simulation agrees with the arithmetic: 31 ms at 30 frames per second. With a true value of 40 ms, the same grid gives {_h('40|30|grid'):.1f} ms. The error matters most when the variability is low."),
    H("fix", "A fix, and its limit"),
    P("The peak does not have to sit on a frame. Fit a parabola through the highest sample and its two neighbours, and take the top of the parabola as the beat time. In the simulation, this brings 30 frames per second back to about 20 ms.",
      "But the simulation is kind. Its peaks are clean and narrow. A pulse wave from a camera has a broad and noisy top, so the real gain is smaller, and a method that works on a finger clip may not carry over."),
    H("take", "What I take from this"),
    CALL("In short",
         "A system can report heart rate correctly and still report a variability number that is mostly sampling error.",
         "Two questions help with any camera-based variability number: what was the frame rate, and how were the beat times refined?",
         "The standard advice for heart-rate variability from an electrocardiogram is a sampling rate of 250 Hz or more. A webcam is far below that."),
    SRC("Task Force of the European Society of Cardiology and the North American Society of Pacing and Electrophysiology (1996). Heart rate variability: standards of measurement, physiological interpretation and clinical use. <em>Circulation</em>."),
])

rec = S["pool"]["recordings"]
tot = sum(rec.values())
a4 = "".join([
    SCOPE,
    H("sizes", "Three public datasets of very different size"),
    '<div class="tablewrap" tabindex="0" role="region" aria-label="Sizes of the three datasets"><table><thead><tr><th>Dataset</th><th class="n">People</th><th class="n">Recordings</th><th>Setting</th></tr></thead><tbody>'
    '<tr><td>UBFC-rPPG</td><td class="n">50</td><td class="n">50</td><td>One webcam video per person</td></tr>'
    '<tr><td>UBFC-Phys</td><td class="n">56</td><td class="n">168</td><td>Three tasks per person: rest, speech, arithmetic</td></tr>'
    '<tr><td>MCD-rPPG</td><td class="n">600</td><td class="n">3,600</td><td>Three cameras, before and after exercise</td></tr></tbody></table></div>',
    bars("Share of all recordings, if the three are simply pooled",
         [(k, 100 * v / tot, f"{100 * v / tot:.1f}%", k != "MCD-rPPG") for k, v in rec.items()], 100, head=("Dataset", "Share of recordings")),
    H("wrong", "What goes wrong"),
    P("In a simple pool, 94 of every 100 recordings come from one dataset. That means one lab, one protocol and one set of cameras. A model can learn that setting very well and still be poor everywhere else.",
      "The pooled test score will not show it. Suppose a model has an error of 2 beats per minute on the large dataset and 8 on the two small ones. These numbers are made up, to show the arithmetic. The pooled average is 0.943 × 2 + 0.057 × 8 = 2.3. It looks fine, and it hides a model that fails on two datasets out of three."),
    H("remedies", "Three remedies"),
    UL("<strong>Take a subset of the large dataset.</strong> Choose it so that it still covers the range of people, for example by age and sex. The cost: most of the large dataset goes unused.",
       "<strong>Balance the batches.</strong> Draw each training batch so that every dataset appears equally often. The cost: the small datasets repeat many times, so the model can memorise them.",
       "<strong>Report each dataset alone.</strong> Give one score per dataset, and keep one dataset out of training completely. The score on that one says how well the model moves to a new setting."),
    P("The first two change what the model learns. The third changes what the reader can see. They work together."),
    H("take", "What I take from this"),
    CALL("In short",
         "The headline number of a pooled test set mostly describes its largest part.",
         "More data from one source is not the same as more variety.",
         "A dataset that the model never saw in training is the most honest test that public data allows."),
    SRC("Bobbia, Macwan, Benezeth, Mansouri and Dubois (2019). Unsupervised skin tissue segmentation for remote photoplethysmography. <em>Pattern Recognition Letters</em>. (UBFC-rPPG)",
        "Meziati Sabour, Benezeth, De Oliveira, Chappé and Yang (2021). UBFC-Phys: a multimodal database for psychophysiological studies of social stress. <em>IEEE Transactions on Affective Computing</em>.",
        "Egorov, Botman, Blinov, Zubkova, Ivaschenko, Kolsanov and Savchenko (2025). Gaze into the Heart: a multi-view video dataset for rPPG and health biomarkers estimation. <em>ACM Multimedia</em>. (MCD-rPPG)"),
])

def CODE(text):
    return f'<pre tabindex="0" role="region" aria-label="Python code"><code>{html.escape(text.strip())}</code></pre>'


def TABLE(label, head, rows):
    """head: (text, is_number). rows: tuples of cell text."""
    cls = lambda num: ' class="n"' if num else ""
    th = "".join(f"<th{cls(num)}>{t}</th>" for t, num in head)
    body = "".join("<tr>" + "".join(f"<td{cls(head[i][1])}>{c}</td>" for i, c in enumerate(r)) + "</tr>" for r in rows)
    return f'<div class="tablewrap" tabindex="0" role="region" aria-label="{label}"><table><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>'


# ---------------------------------------------------------------- reading a spectrogram
SPEC_CODE = '''
import numpy as np
import matplotlib.pyplot as plt
from scipy import signal

# A simulated pulse wave: 120 s at 30 frames per second.
rng = np.random.default_rng(7)
fs = 30
t = np.arange(0, 120, 1 / fs)
rate = np.interp(t, [0, 40, 70, 120], [66, 66, 96, 96])  # beats per minute
phase = 2 * np.pi * np.cumsum(rate / 60) / fs
pulse = np.sin(phase) + 0.35 * np.sin(2 * phase)
pulse += rng.normal(0, 0.7, t.size)                      # noise
move = (t >= 88) & (t < 95)                              # a 7 s movement
pulse[move] += 2.5 * np.sin(2 * np.pi * 0.85 * t[move])
pulse[move] += rng.normal(0, 1.0, move.sum())

window_s = 10                     # try 4 and 30
n = window_s * fs
f, tt, power = signal.spectrogram(
    pulse, fs=fs, window="hann",
    nperseg=n,                    # window length, in samples
    noverlap=int(0.9 * n),        # each window reaches 90% into the last
    nfft=4096,                    # zero padding: a finer grid, not more detail
    detrend="linear")

band = (f >= 0.7) & (f <= 3.0)    # 42 to 180 beats per minute
# Heart rate: the strongest bin of each column.
rate_est = 60 * f[band][power[band].argmax(axis=0)]

# Decibels below the strongest bin.
db = 10 * np.log10(power[band] / power[band].max())
plt.pcolormesh(tt, 60 * f[band], db, vmin=-30, vmax=0, shading="auto")
plt.plot(t, rate, "w--")
plt.xlabel("Time (s)")
plt.ylabel("Frequency (beats per minute)")
plt.colorbar(label="Power (dB below the strongest bin)")
plt.show()
'''

_sp = {w: N[f"spec|{w}"] for w in (4, 10, 30)}
_mv = {w: N[f"move|{w}"] for w in (4, 10, 30)}
a5 = "".join([
    SCOPE,
    H("what", "What the picture shows"),
    P("A pulse signal is a wave, and heart rate is how fast it repeats. A spectrum answers one question about a stretch of signal: how strong is each rhythm in it? A spectrogram asks that question again and again as time moves on, and puts the answers side by side.",
      "Time runs across. Frequency runs up. Colour is strength. Frequency comes in hertz, which is cycles per second, so multiply by 60 to read beats per minute. A steady heartbeat shows as a bright level band. When the heart speeds up, the band climbs."),
    H("code", "The code"),
    P("SciPy does it in one call. The signal below is simulated. It lasts 120 seconds at 30 frames per second. The heart rate stays at 66 beats per minute, rises to 96 over 30 seconds, and stays there. I added noise and one 7 second movement."),
    CODE(SPEC_CODE),
    P("SciPy now marks <code>spectrogram</code> as a legacy function and offers <code>ShortTimeFFT</code> for new code. I use the older call here because it is short to read. The settings mean the same thing in both."),
    H("window", "The window length is a trade"),
    P("The window is the stretch of signal behind each column of the picture. Its length fixes two things at once."),
    UL("<strong>How fine the frequency is.</strong> The frequency bins are 1 / window apart. A 10 second window gives bins 0.1 Hz apart, which is 6 beats per minute. A 4 second window gives 15, and a 30 second window gives 2.",
       "<strong>How fast the picture reacts.</strong> Each column is an average over its whole window. A 30 second window cannot show a change that takes 10 seconds. It smears it."),
    P("A long window gives a sharp frequency and a blurred time. A short window gives the opposite. No setting gives both."),
    FIG("spectrogram-windows.webp", "Three spectrograms of the same simulated pulse wave, computed with windows of 4, 10 and 30 seconds. The band is broad at 4 seconds and thin at 30 seconds.",
        "Simulated. The same 120 seconds, three window lengths. The dashed line is the true heart rate. The short window follows the rise and gives a broad band. The long window gives a thin band, rounds the corners of the rise, and loses 15 seconds at each end.",
        1600, 769),
    P("To put numbers on it, I read the heart rate from the strongest bin of each column and compared it with the true rate. The columns near the movement are left out here."),
    TABLE("Error of the strongest bin for three window lengths",
          [("Window", False), ("Bins apart", True), ("Columns", True), ("Mean error, steady", True), ("Mean error, during the rise", True)],
          [(f"{w} seconds", f"{_sp[w]['resolution_bpm']:.0f}", f"{_sp[w]['columns']}", f"{_sp[w]['mae_steady']:.2f}", f"{_sp[w]['mae_rise']:.2f}") for w in (4, 10, 30)]),
    P("All values are in beats per minute. The 30 second window is the best while the rate is steady and the worst while it changes. The 10 second window is close to the best in both."),
    H("overlap", "Overlap and padding do not add detail"),
    P(f"<strong>Overlap</strong> is how far each window reaches back into the one before. With a 10 second window on this signal, 50% overlap gives {N['overlap|0.5']} columns and 90% gives {N['overlap|0.9']}. The picture looks smoother. But at 90%, neighbouring columns share nine tenths of their samples, so they are not separate measurements.",
      f"<strong>Zero padding</strong>, the <code>nfft</code> setting, does the same along the frequency axis. With 4,096 points the grid is {_mv[10]['grid_bpm']:.2f} beats per minute fine. Two rhythms that are closer than the bin spacing above still merge into one band. The Hann window widens each band a little more, so the bin spacing is the best case."),
    H("read", "What to look for"),
    UL("<strong>One bright band.</strong> That is the pulse. I cut the picture to 0.7 to 3 Hz, which is 42 to 180 beats per minute.",
       "<strong>A fainter copy at twice the rate.</strong> A pulse wave is not a pure sine, so it has a second harmonic. In the 30 second panel it sits at 132 while the heart is at 66. If a tracker reports 132, it may have locked onto this copy.",
       f"<strong>A blob that comes and goes.</strong> Movement is strong and short. Here it sits near 51 beats per minute from 88 to 95 seconds, and it is brighter than the pulse. With the 4 second window, the strongest bin was more than 10 beats per minute wrong in {_mv[4]['off_by_10']} of the {_mv[4]['columns']} columns centred inside the movement. With the 10 second window it was {_mv[10]['off_by_10']} of {_mv[10]['columns']}.",
       "<strong>The edges.</strong> This call gives no column for the first and the last half window.",
       "<strong>The colour scale.</strong> I plot decibels below the strongest bin and cut at -30. On a linear scale, only the strongest blob would show."),
    H("take", "What I take from this"),
    CALL("In short",
         "The question picks the window. A steady rate wants a long window. A changing rate wants a short one.",
         "Overlap and zero padding make the picture smoother. They do not add information.",
         "The strongest bin is not always the heart. I look at the picture before I trust a number that was read from it."),
    SRC("SciPy documentation. <code>scipy.signal.spectrogram</code> and <code>scipy.signal.ShortTimeFFT</code>.",
        "Harris (1978). On the use of windows for harmonic analysis with the discrete Fourier transform. <em>Proceedings of the IEEE</em>."),
])

# ---------------------------------------------------------------- heart rate right, variability wrong
_c = {k: N[f"hrv|{k}"] for k in ("exact", "jitter15", "one_missed", "noisy")}
_sh = N["short"]
FINDING = ('<p class="note">The two findings in this note are from my internship. The explanation uses published studies and a simulation. '
           'The note contains no code, data or screens from the internship.</p>')
a6 = "".join([
    FINDING,
    H("found", "What I found"),
    P("The model I built during my internship predicts a pulse wave from a face video. Heart rate read from that wave was good. Then I computed heart-rate variability from the same wave, and the result was unreliable. RMSSD varied a lot, and it came out above 200 ms.",
      'RMSSD is a common measure of beat-to-beat variability. Take the gaps between beats, take the difference between each gap and the next, and compute the root mean square. <a href="../frame-rate-and-hrv/">The note on frame rate</a> explains it in more detail.'),
    H("normal", "What a normal value looks like"),
    P("Nunan, Sandercock and Brodie reviewed published short recordings of healthy adults. Across the 15 studies that reported RMSSD, the mean was 42 ms, and the values ran from 19 to 75 ms.",
      "So 200 ms is more than four times that mean, and far above the top of that range. The likelier explanation is the measurement and not the heart."),
    H("rmssd", "Why RMSSD and not SDNN"),
    P("I worked with ultra-short recordings, which means shorter than the usual five minutes. The first question was which measure survives a short clip.",
      "SDNN is the standard deviation of all the gaps. It includes slow swings that take minutes, and a short clip sees only part of them. RMSSD compares each gap with the next one, so it does not need the slow part.",
      "Munoz and others tested this on 3,387 adults. At every length they tried, from 10 to 120 seconds, RMSSD agreed better than SDNN with the value from four to five minutes. Nussinovitch and others reached the same conclusion for recordings of 10 seconds and 1 minute.",
      "A simulation shows the reason. I made 500 beat series of five minutes each, with a breathing rhythm, a slower rhythm and a very slow drift. Then I measured only the first 30 and 60 seconds of each."),
    bars("Value from a short clip, as a share of the five-minute value",
         [("RMSSD, first 30 seconds", 100 * _sh["rmssd_ratio_30"], f"{100 * _sh['rmssd_ratio_30']:.0f}%"), ("SDNN, first 30 seconds", 100 * _sh["sdnn_ratio_30"], f"{100 * _sh['sdnn_ratio_30']:.0f}%", M),
          ("RMSSD, first 60 seconds", 100 * _sh["rmssd_ratio_60"], f"{100 * _sh['rmssd_ratio_60']:.0f}%"), ("SDNN, first 60 seconds", 100 * _sh["sdnn_ratio_60"], f"{100 * _sh['sdnn_ratio_60']:.0f}%", M)],
         100, head=("Measure and clip length", "Share of the five-minute value"), note="Simulated. Median of 500 series."),
    P("So RMSSD is the right choice for a short clip. The best measure for the job was the one that came out wrong."),
    H("why", "Why heart rate survives and RMSSD does not"),
    P("Heart rate is an average over the whole window. RMSSD is built from the differences between neighbouring gaps, and it squares them. One bad beat hardly moves an average. It can take over a sum of squares.",
      "Take one minute at 70 beats per minute. The gaps are about 857 ms. Say the true RMSSD is 35 ms. Now the beat detector misses one beat."),
    UL("<strong>Heart rate.</strong> It counts 69 beats in place of 70. The rate falls from 70 to 69.",
       f"<strong>RMSSD.</strong> Two gaps of 857 ms merge into one gap of 1,714 ms. That makes two neighbouring differences of 857 ms. RMSSD becomes √((66 × 35² + 2 × 857²) / 68) = {N['one_missed_arith']:.0f} ms."),
    P("One missed beat in a minute costs heart rate 1 beat per minute. It multiplies RMSSD by more than four.",
      "I checked this with a simulation of 2,000 one-minute windows for each of four cases. In the last case, 3% of the beats are missed, and a false beat is added after 2% of them."),
    bars("Measured RMSSD when the true value is 35 ms",
         [("Every beat timed exactly", _c["exact"]["rmssd"], f"{_c['exact']['rmssd']:.0f} ms", M),
          ("Beat times off by about 15 ms", _c["jitter15"]["rmssd"], f"{_c['jitter15']['rmssd']:.0f} ms"),
          ("One beat missed", _c["one_missed"]["rmssd"], f"{_c['one_missed']['rmssd']:.0f} ms"),
          ("Beat times off by about 25 ms, with missed and extra beats", _c["noisy"]["rmssd"], f"{_c['noisy']['rmssd']:.0f} ms")],
         250, head=("What goes wrong with the beats", "Measured RMSSD"),
         note="Simulated. Median of 2,000 windows of 70 beats. The timing error is random, with a standard deviation of 15 or 25 ms."),
    P(f"In the same four cases, the median heart-rate error was {_c['exact']['hr_err_bpm']:.2f}, {_c['jitter15']['hr_err_bpm']:.2f}, {_c['one_missed']['hr_err_bpm']:.1f} and {_c['noisy']['hr_err_bpm']:.1f} beats per minute.",
      f"In the last case, {100 * _c['noisy']['share_over_200']:.0f}% of the windows gave an RMSSD above 200 ms, while the heart-rate error stayed near 1 beat per minute. That is the pattern I saw: a good heart rate next to a variability far outside the normal range."),
    H("weak", "Where the model was weak"),
    P("The model had three weak spots: low light, movement and darker skin tones. All three are known problems for pulse measurement with a camera, and all three make the pulse harder to find."),
    UL('<strong>Low light.</strong> The pulse is about 1% of the skin signal, as <a href="../what-a-camera-sees/">the first note</a> shows. With less light, the camera noise is larger next to it.',
       '<strong>Movement.</strong> A head movement changes the pixels far more than a heartbeat does. <a href="../reading-a-spectrogram/">The spectrogram note</a> shows what that looks like.',
       "<strong>Darker skin tones.</strong> Nowara, McDuff and Veeraraghavan compared methods on three datasets. They report that the methods worked on every skin type in some settings, but that average performance fell significantly for the darkest one. Bondarenko, Menon and Elgendi reviewed 100 rPPG studies and found that public datasets under-represent darker skin tones."),
    P("I think the weak spots and the variability problem are one problem. A weaker pulse means that more beats are mistimed or missed, and the arithmetic above shows that RMSSD breaks long before heart rate does.",
      "The simulation shows that a few bad beats are enough to explain what I saw. It does not prove that they were the cause."),
    H("take", "What I take from this"),
    CALL("In short",
         "A good heart-rate score says nothing about variability. Each output needs its own test.",
         "I compare a variability number with the normal range before I believe it.",
         "Before computing RMSSD, check the beats. A gap near twice the usual length is more likely a missed beat than a real pause.",
         "One average hides the weak spots. Results should be reported by lighting, movement and skin tone."),
    SRC("Task Force of the European Society of Cardiology and the North American Society of Pacing and Electrophysiology (1996). Heart rate variability: standards of measurement, physiological interpretation and clinical use. <em>Circulation</em>.",
        "Nunan, Sandercock and Brodie (2010). A quantitative systematic review of normal values for short-term heart rate variability in healthy adults. <em>Pacing and Clinical Electrophysiology</em>.",
        "Shaffer and Ginsberg (2017). An overview of heart rate variability metrics and norms. <em>Frontiers in Public Health</em>. I took the values of Nunan and others from the summary table in this paper.",
        "Munoz, van Roon, Riese and others (2015). Validity of (ultra-)short recordings for heart rate variability measurements. <em>PLOS ONE</em>.",
        "Nussinovitch and others (2011). Reliability of ultra-short ECG indices for heart rate variability. <em>Annals of Noninvasive Electrocardiology</em>.",
        "Nowara, McDuff and Veeraraghavan (2020). A meta-analysis of the impact of skin tone and gender on non-contact photoplethysmography measurements. <em>CVPR Workshops</em>.",
        "Bondarenko, Menon and Elgendi (2025). Demographic bias in public remote photoplethysmography datasets. <em>npj Digital Medicine</em>."),
])

ARTICLES = [
    dict(slug="what-a-camera-sees", title="What a camera can see of a heartbeat",
         lead="With each beat, the skin reflects a little less light. A camera can see that, but only just.",
         summary="The pulse is about 1% of the skin colour signal. This note explains the steady part, the pulse part, and why the steady part is removed.", body=a1),
    dict(slug="timestamps-not-index", title="Aligning video and pulse by timestamp, not by index",
         lead="The camera and the contact sensor run on two clocks. This note explains how the pulse signal is put onto the frame times, and what happens if it is not.",
         summary="The camera and the contact sensor run on two clocks. A simulation shows how far a label can move when the two are matched by position.", body=a2),
    dict(slug="reading-a-spectrogram", title="How to read a pulse spectrogram",
         lead="A spectrogram shows which rhythms a signal holds, and when. This note computes one with SciPy, shows what the window length and the overlap change, and lists what to look for.",
         summary="One simulated pulse wave and three window lengths, with the SciPy code. A long window sharpens the frequency and blurs the time.", body=a5),
    dict(slug="frame-rate-and-hrv", title="Why 30 frames per second limits heart-rate variability",
         lead="Heart rate is an average, and a webcam is good enough for it. Heart-rate variability is about the gaps between single beats, and there the frame rate sets a floor.",
         summary="One frame lasts 33 ms. The arithmetic and a simulation show what that does to the time between beats.", body=a3),
    dict(slug="heart-rate-right-hrv-wrong", title="When heart rate is right and heart-rate variability is wrong",
         lead="My model predicted heart rate well. The variability computed from the same output was far outside the normal range. This note explains how both can be true.",
         summary="RMSSD came out above 200 ms while heart rate was good. The arithmetic and a simulation show how a few missed beats do that.", body=a6),
    dict(slug="pooling-datasets", title="Pooling three datasets so that one does not dominate",
         lead="More data helps, unless almost all of it comes from one place.",
         summary="One public dataset has 3,600 recordings and the other two have 218 together. This note explains what a simple pool hides, and three remedies.", body=a4),
]

# The five notes on the home page, most interesting first. The internship page lists all of them in reading order.
FEATURED = ["heart-rate-right-hrv-wrong", "reading-a-spectrogram", "frame-rate-and-hrv", "timestamps-not-index", "what-a-camera-sees"]
