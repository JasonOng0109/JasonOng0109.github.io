"""Builds the public one-page CV: static/files/Ong-Jia-Xi-CV.pdf   (python3 cv.py)

Source: the "Task 2: post-review" tab of the Google Doc "Ong Jia Xi CV - AY26/27", with three changes for the public web:
  1. no phone number;  2. the workshop line says what is delivered and what is planned;  3. the internship bullet with internal results is left out.
The email line is added only when SITE_EMAIL is set.
"""
import subprocess
from pathlib import Path
from site_config import SITE

B = lambda s: f"<b>{s}</b>"
contact = " &nbsp;|&nbsp; ".join(x for x in [
    f'Email: {SITE["email"]}' if SITE["email"] else "",
    'GitHub: <a href="https://github.com/JasonOng0109">github.com/JasonOng0109</a>',
    f'Portfolio: <a href="{SITE["url"]}">{SITE["url"].replace("https://", "")}</a>'] if x)


def entry(left, right, bullets):
    return f'<div class="e"><div class="h"><span>{left}</span><span class="d">{right}</span></div><ul>' + "".join(f"<li>{b}</li>" for b in bullets) + "</ul></div>"


html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Ong Jia Xi (Jason) - CV</title><style>
@page{{size:A4;margin:11mm 13mm}}
body{{font:9.1pt/1.32 "Helvetica Neue",Helvetica,Arial,"Liberation Sans",sans-serif;color:#111;margin:0}}
h1{{font-size:17pt;margin:0;text-align:center}} .c{{text-align:center;margin:2pt 0 5pt}} a{{color:#111;text-decoration:none}}
h2{{font-size:9.6pt;letter-spacing:.06em;border-bottom:.8pt solid #111;margin:6.5pt 0 3pt;padding-bottom:1pt}}
.e{{margin-bottom:3pt}} .h{{display:flex;justify-content:space-between;gap:10pt}} .d{{white-space:nowrap}}
ul{{margin:1pt 0 0;padding-left:13pt}} li{{margin:0 0 .6pt}}
</style></head><body>
<h1>Ong Jia Xi (Jason)</h1><p class="c">{contact}</p>
<h2>EDUCATION</h2>
{entry(B("National University of Singapore,") + " BSc (Hons) Data Science, minor in Computer Science", "Aug 2023 - Jul 2027", [
  B("GPA: 4.91/5.0") + ", on track for first-class honours (" + B("4× Dean’s List") + ")",
  B("Top student of 57") + " in Data Management (SQL, NoSQL); " + B("among the top students of 214") + " in Machine Learning",
  B("Coursework:") + " Machine Learning, Natural Language Processing and LLMs, Big Data Systems, Data Science Practice, Regression Analysis (all A+); Artificial Intelligence, Data Structures and Algorithms (both A)"])}
{entry(B("Hong Kong University of Science and Technology (Guangzhou),") + " Deep Learning (summer)", "Jun 2025 - Jul 2025", [
  "Individual research project in " + B("explainable AI (XAI)") + " on 2,000 chest X-rays: fused heat maps from 4 explanation methods on 5 CNN and Transformer models, raising their consistency score by " + B("0.17") + " (average before: 0.51)",
  "Implemented CNN and Transformer models from scratch"])}
<h2>EXPERIENCE</h2>
{entry(B("Data Scientist Intern, Danone"), "Jan 2026 - Jun 2026", [
  "Independently developed an end-to-end " + B("remote photoplethysmography (rPPG)") + " system that estimates heart rate and biomarkers from face video, from data sourcing and model building to a real-time web application",
  "Built an " + B("OpenCV and PyTorch") + " pipeline to standardise and preprocess three public video datasets (over " + B("2 TB") + ")"])}
<h2>PROJECTS</h2>
{entry(B("Real-Time Payment Fraud Detection System") + " (team lead, six members; course grade A+)", "Nov 2026", [
  "Owned one of its six models: a " + B("LightGBM risk scorer") + " for cards with little history (241,000 training rows)",
  "Redesigned its features and calibration after error analysis: the system caught " + B("400 of 2,061") + " validation frauds, up from " + B("81") + ", with " + B("precision held at 82%") + " and under 1% of transactions flagged",
  "Deployed it with " + B("Docker") + " (99% of calls under 10 ms) and scored a simulated 100,000-transaction stream"])}
{entry(B("LLM Evaluation: How Agents Weigh Repeated Evidence") + ' (team lead, five members; <a href="https://github.com/JasonOng0109/dsa4213-agent-project">GitHub</a>)', "Nov 2026", [
  "Built a " + B("Python evaluation pipeline") + " on " + B("LLM APIs") + " and ran " + B("20,280 controlled trials") + " on Claude Opus, Claude Sonnet and GPT-5.4, to test how multi-agent systems handle one weak source repeated by several agents",
  "Found that when two agents repeated the weak source against one reliable report, every model followed it in " + B("over 94%") + " of 480 trials; naming the primary source made " + B("every answer") + " correct"])}
<h2>TEACHING AND LEADERSHIP</h2>
{entry(B("Teaching Assistant in AI, IT1244 (Undergraduate) and MSI5001 (Master’s), NUS"), "Jan 2025 - Present", [
  "Named to the " + B("Honour List of Student Tutors") + " for 2025/26",
  "Designed content and taught machine learning (regression, KNN, clustering) and deep learning (CNN, RNN, LSTM, Transformer) to over " + B("150 undergraduates"),
  "Presented a code demo on model deployment and versioning with " + B("MLflow") + " to " + B("100 Master’s students"),
  "Advised " + B("30 capstone teams") + " on preprocessing and modelling of tabular, image, text and audio data"])}
{entry(B("Workshop Director, NUS Statistics and Data Science Society"), "Aug 2026 - Present", [
  "Lead a " + B("team of 12") + " on a programme of " + B("9 workshops") + " (machine learning, computer vision, retrieval-augmented generation, explainable AI, multi-agent systems): 4 delivered in Semester 1, 5 planned for Semester 2",
  "As Workshop Executive (2025/26), taught deep learning, cloud computing, recommender systems and Direct Preference Optimisation (DPO) to " + B("over 200 students")])}
<h2>SKILLS</h2>
<ul><li>{B("Programming:")} Python, SQL, R, Java, C, JavaScript, MATLAB</li><li>{B("Machine learning:")} PyTorch, TensorFlow/Keras, LightGBM, OpenCV, MLflow, Optuna, NLTK</li>
<li>{B("LLMs and agents:")} LLM APIs, LLM evaluation, MCP, Claude Code, agentic workflow design</li><li>{B("Data and deployment:")} Databricks, Hadoop, Spark, Docker, Git, Linux</li>
<li>{B("Languages:")} English, Chinese, Malay, Cantonese, Hokkien (fluent); Japanese (elementary)</li></ul>
</body></html>"""
tmp = Path("/tmp/cv.html"); tmp.write_text(html, encoding="utf-8")
out = Path(__file__).parent / "static/files/Ong-Jia-Xi-CV.pdf"; out.parent.mkdir(parents=True, exist_ok=True)
subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={out}", str(tmp)], check=True, capture_output=True)
print("wrote", out, out.stat().st_size, "bytes")
