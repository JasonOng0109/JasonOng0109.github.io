# Where each number comes from

Checked on 30 Dec 2026. "Facts file" is my own list of checked facts for this site.

| Page | Numbers | Source |
|---|---|---|
| Home, About | GPA 4.91, four Dean's Lists, Honour List 2025/26, graduating 2027 | Facts file; CV (Google Doc "Ong Jia Xi CV - AY26/27", tab "Task 2: post-review") |
| Home, About | 150 undergraduates, 30 capstone teams, 100 Master's students, team of 12, over 200 students | CV, same tab |
| Home, About | Four workshops delivered, five planned | Facts file (the CV says nine delivered; the site does not) |
| About | Top student of 57; among the top students of 214 | CV, same tab |
| Fraud | Everything on the page | Team repository `docs/model-cards/cold-start-risk-scorer.md`, `docs/system.md`, decisions 0005, 0007, 0014, 0019. 241,165 rows, 55.6 ms and the 100,000-transaction stream: facts file |
| LLM evaluation | 20,280 trials; 454 to 479 of 480; 37 of 40 cases; 331 of 360; every trial right | `report/main.pdf`, project summary, in the public repository. US$50: facts file |
| Weed classification | 97.15% accuracy, macro precision 0.979, recall 0.986, F1 0.982; class sizes 6,374 and 102; per-class accuracy; 21.3 of 85.8 million parameters | Outputs of `CS3244_new_weed_vit_base_V2.ipynb` (Google Drive). 92% and 86%, rotation result: CV tab 1 |
| Breast cancer | Concordance, shift penalties, intervals | `results/study.json` and `docs/REPORT.md` in the private repository |
| Breast cancer | Safe limits, 79% and 88% | `docs/VERSION-4.md` |
| Breast cancer | Public scores 0.69 and 0.72 | `docs/VERSION-5.md`, `docs/PUBLIC-SCORES.md` |
| Chest X-rays | 5 models, 4 methods, 2,000 images, about 65,000 training images, AUROC near 0.85 | Course presentation "DSAA2012 Presentation.pptx" (Google Drive) |
| Chest X-rays | +0.17 from 0.51 | Facts file |
| Internship | Sole developer, Jan to Jun 2026, three public datasets, over 2 TB | Facts file; CV |
| Notes | All plotted values | `sims.py` (synthetic). Dataset sizes: the three dataset papers cited in the note |
| Notes | Spectrogram note and heart-rate variability note: every plotted and quoted simulation value | `sims_notes.py` (synthetic), which writes `data/notes_sims.json` and the spectrogram figure |
| Notes | Normal RMSSD: mean 42 ms, 19 to 75 ms, 15 studies | Nunan and others 2010, as tabled in Shaffer and Ginsberg 2017 |
| Notes | RMSSD above 200 ms next to a good heart rate; weak spots in low light, movement and darker skin tones | My own account of my internship results. No figure, data or code from the internship is shown |
| Home | Logos of schools, employer and tools | Files I downloaded; `logos_prep.py` only crops, flattens and scales them |

## Changed from the CV on purpose

- The site and the public CV say four workshops delivered and five planned.
- The public CV has no phone number, and leaves out the internship bullet with internal results.
