#!/usr/bin/env python3
"""Builds the static site into ./out.  Usage: python3 build.py   (settings: site_config.py)

No framework. Jinja2 templates below, content in content_projects.py and content_articles.py, charts in charts.py.
To add a project: add one dict to PROJECTS (or MORE) in content_projects.py and run this file again.
"""
import re
import shutil
from pathlib import Path
from jinja2 import Environment, BaseLoader
from site_config import SITE
from content_projects import PROJECTS, MORE
from content_articles import ARTICLES

ROOT = Path(__file__).parent
OUT = ROOT / "out"

ICON = dict(
    sun='<svg class="sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>',
    moon='<svg class="moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg>',
    home='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 11l8-7 8 7v8a1 1 0 0 1-1 1h-4v-6h-6v6H5a1 1 0 0 1-1-1z"/></svg>',
    about='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4 20c1.2-3.6 4.3-5 8-5s6.8 1.4 8 5"/></svg>',
    work='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3.5" y="3.5" width="7" height="7" rx="2"/><rect x="13.5" y="3.5" width="7" height="7" rx="2"/><rect x="3.5" y="13.5" width="7" height="7" rx="2"/><rect x="13.5" y="13.5" width="7" height="7" rx="2"/></svg>',
    intern='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 12h4l2-6 4 12 2-6h6"/></svg>',
    down='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 4v11M7 11l5 5 5-5M5 20h14"/></svg>',
)
ARR = '<span class="arr" aria-hidden="true">→</span>'
MAIL = '{% if site.email %}<a class="btn primary" data-actor="mail" href="mailto:{{ site.email }}">Email me</a>{% endif %}'

BASE = """<!doctype html>
<html lang="en" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{{ title }}</title>
<meta name="description" content="{{ desc }}">
<meta name="color-scheme" content="light dark">
<link rel="canonical" href="{{ site.url }}/{{ path }}">
<meta property="og:type" content="website"><meta property="og:title" content="{{ og_title or title }}"><meta property="og:description" content="{{ desc }}">
<meta property="og:url" content="{{ site.url }}/{{ path }}"><meta property="og:image" content="{{ site.url }}/img/og.png"><meta name="twitter:card" content="summary_large_image">
<script>(function(){var d=document.documentElement;d.classList.remove('no-js');var t;try{t=localStorage.getItem('theme')}catch(e){}d.dataset.theme=t||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light')})()</script>
<link rel="preload" href="{{ rel }}fonts/bricolage-grotesque.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{{ rel }}fonts/instrument-sans.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{{ rel }}css/site.css">
<link rel="stylesheet" href="{{ rel }}sprites/sprites.css">
<link rel="icon" href="{{ rel }}img/favicon-32.png" type="image/png" sizes="32x32">
<link rel="icon" href="{{ rel }}img/favicon-192.png" type="image/png" sizes="192x192">
<link rel="apple-touch-icon" href="{{ rel }}img/apple-touch-icon.png">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{% if progress %}<div class="progress" aria-hidden="true"></div>{% endif %}
<header class="topbar">
  <nav class="nav glass-live" aria-label="Main">
    <a class="brand" data-actor="hang" data-actor-from="under" href="{{ rel }}"{% if nav == 'home' %} aria-current="page"{% endif %}>Jason Ong</a>
    <ul class="nav-links">
      <li><a data-actor="hang" data-actor-from="under" href="{{ rel }}about/"{% if nav == 'about' %} aria-current="{{ 'page' if path == 'about/' else 'true' }}"{% endif %}>About</a></li>
      <li><a data-actor="hang" data-actor-from="under" href="{{ rel }}work/"{% if nav == 'work' %} aria-current="{{ 'page' if path == 'work/' else 'true' }}"{% endif %}>Projects</a></li>
      <li><a data-actor="hang" data-actor-from="under" href="{{ rel }}internship/"{% if nav == 'internship' %} aria-current="{{ 'page' if path == 'internship/' else 'true' }}"{% endif %}>Internship</a></li>
    </ul>
    <button class="theme-btn" type="button" data-actor="theme" data-actor-from="under" data-theme-toggle aria-pressed="false" aria-label="Switch colour mode">{{ icon.sun }}{{ icon.moon }}<span class="t">Light</span></button>
  </nav>
</header>
<main id="main">
{{ body }}
</main>
<footer class="foot wrap">
  <section class="contact glass" aria-labelledby="contact-h">
    <div><h2 id="contact-h">Get in touch</h2><p>I am looking for Data Scientist, AI Engineer and ML Engineer roles.</p></div>
    <div class="actions">
      """ + MAIL + """
      <a class="btn{{ '' if site.email else ' primary' }}" href="{{ rel }}{{ site.cv }}" download data-actor="jump" data-actor-at="center">{{ icon.down }}CV (PDF)</a>
      <a class="btn" data-actor="type" data-actor-at="center" href="{{ site.github }}" rel="me noopener">GitHub</a>
      <a class="btn" data-actor="card" data-actor-from="right" href="{{ site.linkedin }}" rel="me noopener">LinkedIn</a>
    </div>
  </section>
  <small>{{ site.name }}{% if site.email %} | {{ site.email }}{% endif %}<br>This site uses no trackers and no cookies. It only remembers your colour mode, in your own browser.</small>
</footer>
<nav class="tabbar glass-live" aria-label="Sections">
  <a href="{{ rel }}"{% if nav == 'home' %} aria-current="page"{% endif %}>{{ icon.home }}Home</a>
  <a href="{{ rel }}about/"{% if nav == 'about' %} aria-current="page"{% endif %}>{{ icon.about }}About</a>
  <a href="{{ rel }}work/"{% if nav == 'work' %} aria-current="{{ 'page' if path == 'work/' else 'true' }}"{% endif %}>{{ icon.work }}Projects</a>
  <a href="{{ rel }}internship/"{% if nav == 'internship' %} aria-current="{{ 'page' if path == 'internship/' else 'true' }}"{% endif %}>{{ icon.intern }}Internship</a>
</nav>
<script src="{{ rel }}js/site.js" defer></script>
<script src="{{ rel }}js/actors.js" defer></script>
{% if demo %}<script src="{{ rel }}js/demos.js" defer></script>{% endif %}
</body>
</html>
"""

PORTRAIT = """<picture><source type="image/webp" srcset="{{ rel }}img/jason-480.webp 480w, {{ rel }}img/jason-800.webp 800w" sizes="(max-width:760px) 320px, 400px">
<img src="{{ rel }}img/jason-800.jpg" srcset="{{ rel }}img/jason-480.jpg 480w, {{ rel }}img/jason-800.jpg 800w" sizes="(max-width:760px) 320px, 400px" width="800" height="1000" alt="Jason Ong, smiling, in front of red maple trees in a Japanese garden" {{ loading }}></picture>"""

CARD = """<a class="card glass reveal{{ ' big' if big else '' }}" href="{{ rel }}work/{{ p.slug }}/" data-kind="{{ p.kind }}" data-actor="{{ p.actor or 'search' }}" data-actor-at="right" data-actor-stage="self">
  <div class="media thumb">{{ p.thumb }}</div>
  <div class="body"><p class="label">{{ p.meta }}</p><{{ h }}>{{ p.title }}</{{ h }}><p class="metric">{{ p.metric }}</p><p class="cap">{{ p.cap }}</p></div>
  <p class="limit"><span><b class="label">What I learned</b>{{ p.limit }}</span><span class="go">Read {{ arr }}</span></p>
</a>"""

ROLES = """<article class="glass pad stack role" id="ta"><p class="label">Jan 2025 to present</p><h3>Teaching Assistant in AI</h3><p class="org">IT1244 (undergraduate) and MSI5001 (Master's), NUS</p>
<p>Honour List of Student Tutors for 2025/26. I teach the basics of machine learning and deep learning to over 150 undergraduates, and I advise 30 capstone teams on their data pipelines and models. I also gave a code demo on model deployment and versioning with MLflow to 100 Master's students.</p></article>
<article class="glass pad stack role" id="workshops"><p class="label">Aug 2026 to present</p><h3>Workshop Director</h3><p class="org">NUS Statistics and Data Science Society</p>
<p>I lead a team of 12. We delivered four workshops in Semester 1 of 2026/27: data analysis with LLMs, machine learning, computer vision, and retrieval-augmented generation. Five more are planned for Semester 2. In 2025/26, as Workshop Executive, I taught deep learning, cloud computing, recommender systems and Direct Preference Optimisation to over 200 students.</p></article>"""

HOME = """
<div class="wrap">
<section class="hero">
  <p class="status live glass" data-actor="wave" data-actor-auto data-actor-delay="350">
    <span class="sr">Live. Your next Data Scientist, AI Engineer or ML Engineer.</span>
    <span class="state" aria-hidden="true"><span class="boot">Deploying jason.ong …</span><span class="on"><b>Live</b><span>your next</span><span class="rot"><b>Data Scientist</b><b>AI Engineer</b><b>ML Engineer</b></span></span></span>
  </p>
  <h1 class="golive">{{ headline }}</h1>
  <div class="actions"><a class="btn primary" data-actor="search" data-actor-at="before" href="work/">See my work {{ arr }}</a><a class="btn" data-actor="jump" data-actor-from="right" data-actor-at="after" href="{{ site.cv }}" download>{{ icon.down }}Download CV</a></div>
</section>

<section class="section" aria-labelledby="about-h">
  <div class="about">
    <div class="portrait reveal">{{ portrait }}</div>
    <div class="text reveal">
      <h2 id="about-h">About me</h2>
      <p>I am Jason, a final-year undergraduate at the National University of Singapore (NUS), studying for a BSc (Hons) in Data Science and Analytics with a minor in Computer Science.</p>
      <p>I enjoy building ML systems with a purpose, especially in health and finance. I also have a strong interest in Explainable AI, to make black-box models intuitive and trustworthy.</p>
      <p>In the same way, I love untangling complex concepts into digestible bits and sharing them with others. That is why I work as a teaching assistant for two AI courses and as the Workshop Director of the NUS Statistics and Data Science Society.</p>
      <ul class="wins" aria-label="Achievements" data-actor="cheer" data-actor-at="right" data-actor-box>
        <li class="win glass"><i class="pxi" data-i="trophy" aria-hidden="true"></i><span><b>4.91</b><small>CGPA, out of 5.0</small></span></li>
        <li class="win glass"><i class="pxi" data-i="medal" aria-hidden="true"></i><span><b>4×</b><small>Dean's List</small></span></li>
        <li class="win glass"><i class="pxi" data-i="star" aria-hidden="true"></i><span><b>2025/26</b><small>Honour List of Student Tutors</small></span></li>
      </ul>
      <p><a class="btn" data-actor="coffee" data-actor-at="center" href="about/">More about me {{ arr }}</a></p>
    </div>
  </div>
</section>

<section class="section" aria-labelledby="work-h">
  <div class="section-head"><div><h2 id="work-h">Featured projects</h2><p>The five projects I have built that I am most proud of.</p></div><a class="btn" data-actor="point" data-actor-from="left" data-actor-at="center" href="work/">See all projects {{ arr }}</a></div>
  <div class="grid bento">{{ cards }}</div>
</section>

<section class="section" aria-labelledby="intern-h">
  <div class="section-head"><div><h2 id="intern-h">Internship</h2></div><a class="btn" data-actor="read" data-actor-at="center" href="internship/">See all articles {{ arr }}</a></div>
  <div class="glass split reveal">
    <div class="stack">
      <p class="label">Data Scientist Intern | Danone | Jan to Jun 2026</p>
      <h3 style="font-size:clamp(1.4rem,2.6vw,1.9rem)">Remote photoplethysmography (rPPG)</h3>
      <p class="sub">rPPG reads a person's pulse from an ordinary face video, with no sensor on the skin. I built the whole system on my own, from data sourcing to a real-time web app. From the pulse wave it estimates heart rate and heart rate variability (HRV), the signals that other health biomarkers build on. I used PyTorch, OpenCV and three public datasets.</p>
      <ul class="chips" aria-label="Pipeline"><li class="chip">1 Face video</li><li class="chip">2 Skin region</li><li class="chip">3 Pulse wave</li><li class="chip">4 Heart rate</li></ul>
    </div>
    <div class="stack tight">
      <p class="label">Featured articles</p>
      <ul class="rows plain">{% for a in articles[:5] %}<li><a class="row" href="internship/{{ a.slug }}/"><span>{{ a.title }}</span>{{ arr }}</a></li>{% endfor %}</ul>
    </div>
  </div>
</section>

</div>
"""

WORK = """
<div class="wrap">
<header class="page-head">
  <ol class="crumbs"><li><a href="{{ rel }}">Home</a></li><li aria-current="page">Projects</li></ol>
  <h1>All projects</h1>
  <p class="lead">Every project has its own page with the question, what I built, the results and the limits. The first five are the ones I would talk about first.</p>
  <div class="actions" role="group" aria-label="Filter projects">
    <button class="chip" type="button" data-filter="all" aria-pressed="true">All</button>
    <button class="chip" type="button" data-filter="team" aria-pressed="false">Team projects</button>
    <button class="chip" type="button" data-filter="individual" aria-pressed="false">Individual</button>
    <button class="chip" type="button" data-filter="internship" aria-pressed="false">Internship</button>
    <button class="chip" type="button" data-filter="other" aria-pressed="false">In progress and teaching</button>
    <span class="sub" data-count aria-live="polite" style="align-self:center;font-size:.9rem">{{ total }} projects</span>
  </div>
</header>
<div class="grid bento">
{{ cards }}
<a class="card glass reveal" href="{{ rel }}internship/" data-kind="internship" data-actor="pulse" data-actor-at="right" data-actor-stage="self">
  <div class="body" style="padding-top:14px"><p class="label">Internship | Danone | Jan to Jun 2026</p><h2>Heart rate from a face video</h2>
  <p class="cap">A remote photoplethysmography (rPPG) system that I built alone, from data sourcing to a real-time web app. The page has a simulated demo and four notes on the ideas behind it.</p></div>
  <p class="limit"><span>The work belongs to Danone, so the page shows public ideas only.</span><span class="go">Open {{ arr }}</span></p>
</a>
{% for m in more %}<a class="card glass reveal half" href="{{ m.url }}" rel="noopener" data-kind="other {{ m.kind }}" data-actor="type" data-actor-at="right" data-actor-stage="self">
  <div class="body" style="padding-top:14px"><p class="label">{{ m.meta }}</p><h2>{{ m.title }}</h2><p class="cap">{{ m.text }}</p></div>
  <p class="limit"><span></span><span class="go">{{ m.cta }} {{ arr }}</span></p>
</a>{% endfor %}
</div>
</div>
"""

PROJECT = """
<div class="wrap">
<header class="page-head">
  <ol class="crumbs"><li><a href="{{ rel }}">Home</a></li><li><a href="{{ rel }}work/">Projects</a></li><li aria-current="page">{{ p.title }}</li></ol>
  <ul class="chips">{% for t in p.tags %}<li class="chip">{{ t }}</li>{% endfor %}</ul>
  <h1>{{ p.title }}</h1>
  <p class="lead">{{ p.lead }}</p>
</header>
{% if p.demo == 'fraud' %}
<section class="demo glass" data-demo="fraud" aria-labelledby="demo-h">
  <div class="bar2"><p class="label" id="demo-h">Simulated demo: synthetic payments, drawn at the real rates of the validation slice</p><button class="btn" type="button" data-play aria-pressed="true">Pause</button></div>
  <canvas width="960" height="400" role="img" aria-label="Animation: dots for payments move from the left to a history check. About 46% go to the cold-start risk scorer and the rest to card profile deviation. A few dots grow larger when the system steps them up or blocks them."></canvas>
  <div class="readouts"><span>Payments <b data-n>0</b></span><span>Sent to my scorer <b data-cold>0%</b></span><span>Stepped up or blocked <b data-acted>0</b></span></div>
</section>
{% endif %}
<section class="grid cols3 kpis" style="margin-top:clamp(14px,2vw,24px)" aria-label="Key numbers">
  {% for v, c in p.kpis %}<div class="kpi glass reveal"><p class="v">{{ v }}</p><p class="c">{{ c }}</p></div>{% endfor %}
</section>
<div class="doc">
  <article class="prose">{{ body }}</article>
  <aside class="aside">
    <div class="glance glass"><p class="label">At a glance</p><dl>{% for k, v in p.glance %}<div class="r"><dt>{{ k }}</dt><dd>{{ v }}</dd></div>{% endfor %}</dl></div>
    <nav class="toc glass" aria-label="On this page"><p class="label">On this page</p><ol>{% for id, t in toc %}<li><a href="#{{ id }}">{{ t }}</a></li>{% endfor %}</ol></nav>
  </aside>
</div>
<nav class="pager" aria-label="More projects">
  <a class="glass" data-actor="point" data-actor-from="right" data-actor-face="left" data-actor-stage="self" href="{{ rel }}work/{{ prev.slug }}/"><span class="label">← Previous project</span><span class="t">{{ prev.title }}</span></a>
  <a class="glass next" data-actor="point" data-actor-from="left" data-actor-at="right" data-actor-stage="self" href="{{ rel }}work/{{ next.slug }}/"><span class="label">Next project →</span><span class="t">{{ next.title }}</span></a>
</nav>
<p style="margin-top:20px"><a class="textlink" href="{{ rel }}work/">All projects {{ arr }}</a></p>
</div>
"""

INTERN = """
<div class="wrap">
<header class="page-head">
  <ol class="crumbs"><li><a href="{{ rel }}">Home</a></li><li aria-current="page">Internship</li></ol>
  <ul class="chips"><li class="chip">Danone</li><li class="chip">Data Scientist Intern</li><li class="chip">Jan to Jun 2026</li><li class="chip">Sole developer</li></ul>
  <h1>Heart rate from a face video</h1>
  <p class="lead">I built a remote photoplethysmography (rPPG) system alone, from data sourcing to a real-time web app. It estimates heart rate from face video.</p>
</header>
<section class="demo glass" data-demo="rppg" aria-labelledby="demo-h">
  <div class="bar2"><p class="label" id="demo-h">Simulated demo: synthetic signal, not a recording of the real app</p><button class="btn" type="button" data-play aria-pressed="true">Pause</button></div>
  <canvas width="960" height="400" role="img" aria-label="Animation: an outline of a head with a marked skin region, and a pulse wave that scrolls from right to left. A dot marks each beat."></canvas>
  <div class="readouts"><span>Heart rate <b data-hr>72</b> beats per minute</span><span>Time between beats <b data-ibi>830</b> ms</span></div>
</section>
<section class="section" aria-labelledby="scope-h">
  <aside class="callout glass"><p class="label acc" id="scope-h">What this page covers</p>
  <p>The work belongs to Danone. So this page does not show its code, data, screens or results. The demo above is a simulation, and the notes below explain public ideas with public datasets and synthetic data.</p></aside>
</section>
<section class="section" aria-labelledby="did-h">
  <div class="section-head"><div><h2 id="did-h">What I did</h2></div></div>
  <div class="grid cols2">
    <div class="glass pad stack"><h3>From data to a running app</h3><p class="sub">I was the only developer. I found and downloaded the data, built the preprocessing, trained the models, and built a web app that shows a heart rate from a webcam in real time.</p></div>
    <div class="glass pad stack"><h3>Three public datasets, one pipeline</h3><p class="sub">I built an OpenCV and PyTorch pipeline that brings three public video datasets (over 2 TB) into one format: UBFC-rPPG, UBFC-Phys and MCD-rPPG.</p></div>
  </div>
</section>
<section class="section" aria-labelledby="how-h">
  <div class="section-head"><div><h2 id="how-h">How an rPPG system works</h2><p>These four steps are common to published systems.</p></div></div>
  <div class="grid cols4 steps">
    <div class="step glass reveal"><p class="n">1</p><h3>Face video</h3><p>Decode the frames, and keep the real time of each frame.</p></div>
    <div class="step glass reveal"><p class="n">2</p><h3>Skin region</h3><p>Find the face and hold the crop steady from frame to frame.</p></div>
    <div class="step glass reveal"><p class="n">3</p><h3>Pulse wave</h3><p>A neural network estimates the pulse signal from small colour changes.</p></div>
    <div class="step glass reveal"><p class="n">4</p><h3>Heart rate</h3><p>Read the rate from the frequency of the signal, or from its peaks.</p></div>
  </div>
</section>
<section class="section" aria-labelledby="notes-h">
  <div class="section-head"><div><h2 id="notes-h">Notes on the ideas behind it</h2><p>Each note explains one idea that an rPPG system depends on, with a small simulation.</p></div></div>
  <div class="grid cols2">
  {% for a in articles %}<a class="card glass reveal" data-actor="read" data-actor-at="right" data-actor-stage="self" href="{{ a.slug }}/"><div class="body" style="padding-top:14px"><p class="label acc">Note 0{{ loop.index }}</p><h3>{{ a.title }}</h3><p class="cap">{{ a.summary }}</p></div>
  <p class="limit"><span></span><span class="go">Read the note {{ arr }}</span></p></a>{% endfor %}
  </div>
</section>
</div>
"""

ARTICLE = """
<div class="wrap">
<div class="doc">
  <article class="prose">
    <header class="page-head" style="padding-top:clamp(8px,2vw,24px)">
      <ol class="crumbs"><li><a href="{{ rel }}">Home</a></li><li><a href="{{ rel }}internship/">Internship</a></li><li aria-current="page">Note 0{{ n }}</li></ol>
      <ul class="chips"><li class="chip">Note 0{{ n }} of 0{{ count }}</li><li class="chip">rPPG</li></ul>
      <h1 style="font-size:clamp(2rem,4.6vw,3.2rem)">{{ a.title }}</h1>
      <p class="lead">{{ a.lead }}</p>
    </header>
    {{ body }}
    <nav class="pager" aria-label="More notes">
      {% if prev %}<a class="glass" data-actor="point" data-actor-from="right" data-actor-face="left" data-actor-stage="self" href="{{ rel }}internship/{{ prev.slug }}/"><span class="label">← Previous note</span><span class="t">{{ prev.title }}</span></a>{% else %}<a class="glass" data-actor="point" data-actor-from="right" data-actor-face="left" data-actor-stage="self" href="{{ rel }}internship/"><span class="label">← Back</span><span class="t">Internship</span></a>{% endif %}
      {% if next %}<a class="glass next" data-actor="point" data-actor-from="left" data-actor-at="right" data-actor-stage="self" href="{{ rel }}internship/{{ next.slug }}/"><span class="label">Next note →</span><span class="t">{{ next.title }}</span></a>{% else %}<a class="glass next" data-actor="point" data-actor-from="left" data-actor-at="right" data-actor-stage="self" href="{{ rel }}work/"><span class="label">Next →</span><span class="t">All work</span></a>{% endif %}
    </nav>
  </article>
  <aside class="aside"><nav class="toc glass" aria-label="On this page"><p class="label">On this page</p><ol>{% for id, t in toc %}<li><a href="#{{ id }}">{{ t }}</a></li>{% endfor %}</ol></nav></aside>
</div>
</div>
"""

ABOUT = """
<div class="wrap">
<header class="page-head">
  <ol class="crumbs"><li><a href="{{ rel }}">Home</a></li><li aria-current="page">About</li></ol>
</header>
<section class="about" style="align-items:start">
  <div class="portrait">{{ portrait }}</div>
  <div class="text">
    <h1 style="font-size:clamp(2.1rem,5.2vw,3.9rem)">About me</h1>
    <p>I am Jason (Ong Jia Xi). I study Data Science and Analytics at the National University of Singapore, and I graduate in 2027.</p>
    <p>I like to build the whole system myself: get the data, train the model, put it in front of users, then find where it fails. I did this alone for six months at Danone, where I built a system that reads heart rate from face video. I did it in teams for my course projects, three of which I led.</p>
    <p>I also teach. I am a teaching assistant for two AI courses at NUS, and I direct the workshops of the NUS Statistics and Data Science Society.</p>
    <p>I am looking for Data Scientist, AI Engineer and ML Engineer roles. I like work where the result reaches people, which is why health interests me most.</p>
    <div class="actions">""" + MAIL + """<a class="btn{{ '' if site.email else ' primary' }}" href="{{ rel }}{{ site.cv }}" download data-actor="jump" data-actor-at="center">{{ icon.down }}CV (PDF)</a><a class="btn" data-actor="type" data-actor-at="center" href="{{ site.github }}" rel="me noopener">GitHub</a></div>
  </div>
</section>
<section class="section" aria-labelledby="edu-h">
  <div class="section-head"><div><h2 id="edu-h">Education</h2></div></div>
  <div class="grid cols2">
    <article class="glass pad stack role"><p class="label">Aug 2023 to Jul 2027</p><h3>BSc (Hons) Data Science and Analytics</h3><p class="org">National University of Singapore | minor in Computer Science</p>
    <p>GPA 4.91 / 5.0, and on the Dean's List four times. Top student of 57 in Data Management (SQL and NoSQL), and among the top students of 214 in Machine Learning.</p></article>
    <article class="glass pad stack role"><p class="label">Jun to Jul 2025</p><h3>Deep Learning, summer course</h3><p class="org">Hong Kong University of Science and Technology (Guangzhou)</p>
    <p>An individual project on explainable AI for chest X-rays. I also implemented CNN and Transformer models from scratch. <a class="textlink" href="{{ rel }}work/chest-xray-attribution/">See the project {{ arr }}</a></p></article>
  </div>
</section>
<section class="section" aria-labelledby="exp-h">
  <div class="section-head"><div><h2 id="exp-h">Experience</h2></div></div>
  <a class="glass pad stack role" href="{{ rel }}internship/" style="text-decoration:none;display:flex"><p class="label">Jan to Jun 2026</p><h3>Data Scientist Intern, Danone</h3>
  <p>I built, alone, a remote photoplethysmography (rPPG) system that estimates heart rate from face video, from data sourcing to a real-time web app.</p><span class="textlink">Open the internship page {{ arr }}</span></a>
</section>
<section class="section" aria-labelledby="teaching">
  <div class="section-head"><div><h2 id="teaching">Teaching and leadership</h2></div></div>
  <div class="grid cols2">{{ roles }}</div>
</section>
<section class="section" aria-labelledby="skills-h">
  <div class="section-head"><div><h2 id="skills-h">Skills</h2></div></div>
  <div class="glass pad"><dl style="margin:0;display:grid;gap:18px">
  {% for k, vs in skills %}<div class="skillrow"><dt class="sub" style="font-weight:600;font-size:.95rem">{{ k }}</dt><dd style="margin:0"><ul class="chips">{% for v in vs %}<li class="chip">{{ v }}</li>{% endfor %}</ul></dd></div>{% endfor %}
  </dl></div>
</section>
</div>
"""

NOTFOUND = """
<div class="wrap"><section class="hero"><i class="px notfound-px" data-a="think" aria-hidden="true"></i><p class="status glass">Error 404</p><h1>This page does not exist.</h1><p class="lead">The link may be old. These pages do exist:</p>
<div class="actions"><a class="btn primary" href="/">Home</a><a class="btn" href="/work/">All projects</a><a class="btn" href="/internship/">Internship</a><a class="btn" href="/about/">About</a></div></section></div>
"""

SKILLS = [("Programming", ["Python", "SQL", "R", "Java", "C", "JavaScript", "MATLAB"]),
          ("Machine learning", ["PyTorch", "TensorFlow/Keras", "LightGBM", "OpenCV", "MLflow", "Optuna", "NLTK"]),
          ("LLMs and agents", ["LLM APIs", "LLM evaluation", "MCP", "Claude Code", "Agentic workflow design"]),
          ("Data and deployment", ["Databricks", "Hadoop", "Spark", "Docker", "Git", "Linux"]),
          ("Languages", ["English", "Chinese", "Malay", "Cantonese", "Hokkien", "Japanese (elementary)"])]

env = Environment(loader=BaseLoader(), autoescape=False)

HOME_TITLE = "You found me ₍₍⚞(˶&gt;ᗜ&lt;˶)⚟⁾⁾"                      # browser tab only; link previews keep the plain title
HEADLINE = "I build [ML systems] that make an impact."              # words in [ ] get the flowing colour
ACTORS = {"fraud-detection": "search", "llm-repeated-evidence": "think", "weed-classification": "cheer",
          "breast-cancer-progression": "read", "chest-xray-attribution": "search"}   # what pixel Jason does on each card


def headline(text):
    """Wrap each word so the words can come in one after another."""
    out, flow, i = [], False, 0
    for word in text.split():
        if word.startswith("["):
            flow, word = True, word[1:]
        end = word.endswith("]") or "]" in word
        word = word.replace("]", "")
        out.append(f'<span class="w{" flow" if flow else ""}" style="--i:{i}">{word}</span>')
        i += 1
        if end:
            flow = False
    return " ".join(out)


def toc_of(html):
    return re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', html)


def page(path, title, desc, nav, tpl, rel="", progress=False, demo=False, og_title=None, **ctx):
    common = dict(site=SITE, rel=rel, icon=ICON, arr=ARR, path=path)
    body = env.from_string(tpl).render(**common, **ctx)
    html = env.from_string(BASE).render(**common, title=title, desc=desc, nav=nav, body=body, progress=progress, demo=demo, og_title=og_title)
    dest = OUT / path / "index.html" if not path.endswith(".html") else OUT / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(html, encoding="utf-8")
    return path


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / "static", OUT)
    shutil.copy(OUT / "img" / "favicon.ico", OUT / "favicon.ico")
    for p in PROJECTS:
        p["actor"] = ACTORS.get(p["slug"], "search")
    (OUT / ".nojekyll").write_text("")

    def R(s, rel, **k):
        return env.from_string(s).render(rel=rel, arr=ARR, site=SITE, icon=ICON, **k)
    paths = []

    cards = "".join(R(CARD, "", p=p, big=(i == 0), h="h3") for i, p in enumerate(PROJECTS))
    paths.append(page("", HOME_TITLE,
                      "Portfolio of Ong Jia Xi (Jason), final-year Data Science and Analytics student at NUS: five projects, an rPPG internship, and what each one can and cannot claim.",
                      "home", HOME, portrait=R(PORTRAIT, "", loading='fetchpriority="high"'), cards=cards, articles=ARTICLES, roles=ROLES,
                      headline=headline(HEADLINE), og_title=f"{SITE['short']} | Data science and machine learning portfolio"))

    cards = "".join(R(CARD, "../", p=p, big=False, h="h2") for p in PROJECTS)
    paths.append(page("work/", f"Things I built | {SITE['short']}", "All projects by Jason Ong: fraud detection, LLM evaluation, image classification, survival modelling, explainable AI, and more.",
                      "work", WORK, rel="../", cards=cards, more=MORE, total=len(PROJECTS) + 1 + len(MORE)))

    for i, p in enumerate(PROJECTS):
        body = env.from_string(p["body"]).render(rel="../../")
        paths.append(page(f"work/{p['slug']}/", f"{p['title']} | {SITE['short']}", p["desc"], "work", PROJECT, rel="../../", progress=True, demo=bool(p["demo"]),
                          p=p, body=body, toc=toc_of(body), prev=PROJECTS[i - 1], next=PROJECTS[(i + 1) % len(PROJECTS)]))

    paths.append(page("internship/", f"Heart rate from a face video | {SITE['short']}",
                      "Jason Ong's internship at Danone: a remote photoplethysmography (rPPG) system built alone, with a simulated demo and four notes on the ideas behind it.",
                      "internship", INTERN, rel="../", demo=True, articles=ARTICLES))
    for i, a in enumerate(ARTICLES):
        paths.append(page(f"internship/{a['slug']}/", f"{a['title']} | {SITE['short']}", a["summary"], "internship", ARTICLE, rel="../../", progress=True,
                          a=a, body=a["body"], toc=toc_of(a["body"]), n=i + 1, count=len(ARTICLES),
                          prev=ARTICLES[i - 1] if i else None, next=ARTICLES[i + 1] if i + 1 < len(ARTICLES) else None))

    paths.append(page("about/", f"Nice to meet you | {SITE['short']}", "About Ong Jia Xi (Jason): education, internship, teaching and skills.", "about", ABOUT, rel="../",
                      portrait=R(PORTRAIT, "../", loading='fetchpriority="high"'), roles=ROLES, skills=SKILLS))
    page("404.html", f"You lost me (・_・;) | {SITE['short']}", "This page does not exist on the portfolio site of Jason Ong. Go back to the home page.", "", NOTFOUND, rel="/")

    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
                                     "".join(f"  <url><loc>{SITE['url']}/{p}</loc></url>\n" for p in paths) + "</urlset>\n")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE['url']}/sitemap.xml\n")
    print(f"built {len(paths) + 1} pages into {OUT}")


if __name__ == "__main__":
    main()
