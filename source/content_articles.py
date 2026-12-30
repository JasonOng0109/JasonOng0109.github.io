"""Articles in the internship section. Public ideas only: published papers, public datasets, and simulations from sims.py.

Nothing here comes from the internship's code, data, screens or results. Keep it that way unless Danone agrees in writing.
"""
import json
from charts import bars, lines
from content_projects import P, H, UL, CALL

S = json.load(open("data/sims.json"))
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

ARTICLES = [
    dict(slug="what-a-camera-sees", title="What a camera can see of a heartbeat",
         lead="With each beat, the skin reflects a little less light. A camera can see that, but only just.",
         summary="The pulse is about 1% of the skin colour signal. This note explains the steady part, the pulse part, and why the steady part is removed.", body=a1),
    dict(slug="timestamps-not-index", title="Aligning video and pulse by timestamp, not by index",
         lead="The camera and the contact sensor run on two clocks. This note explains how the pulse signal is put onto the frame times, and what happens if it is not.",
         summary="The camera and the contact sensor run on two clocks. A simulation shows how far a label can move when the two are matched by position.", body=a2),
    dict(slug="frame-rate-and-hrv", title="Why 30 frames per second limits heart-rate variability",
         lead="Heart rate is an average, and a webcam is good enough for it. Heart-rate variability is about the gaps between single beats, and there the frame rate sets a floor.",
         summary="One frame lasts 33 ms. The arithmetic and a simulation show what that does to the time between beats.", body=a3),
    dict(slug="pooling-datasets", title="Pooling three datasets so that one does not dominate",
         lead="More data helps, unless almost all of it comes from one place.",
         summary="One public dataset has 3,600 recordings and the other two have 218 together. This note explains what a simple pool hides, and three remedies.", body=a4),
]
