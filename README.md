# Pagewise

Find a supporting passage in Python’s help manual without sending a question to a cloud service. The app can decline questions that have too little overlap with the reference. It can still return an irrelevant passage. Always open the cited page.

## Run locally

Use Python 3.10–3.13 with NumPy. The checked-in model and document are ready to use. No model download, account or API key is needed. The only installation that may need internet is NumPy. On macOS or Linux open Terminal in this folder and run

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Open [the local assistant](http://127.0.0.1:8765) on the same machine. Try “What do lambda expressions create?” and open page 154. Then try “What is the hostel fee for first year students?” Stop with Ctrl+C. On Windows use Python 3.12, create a virtual environment with `py -3.12 -m venv .venv` and activate it in PowerShell with `.\.venv\Scripts\Activate.ps1`. The app binds only to the local interface. It makes no external requests and writes no question log. Do not use private records in this demo.

For command-line answers, checks and fresh measurements run

```sh
python assistant.py "Which nonlocal binding is used if several enclosing scopes bind the same name?"
python test_app.py
python measure.py
python campuses.py
```

The benchmark uses the standard Unix resource module for peak process memory. Run it on macOS, Linux or WSL. It replaces evaluation.csv and stats.json. The report here records the original run on a Linux x86-64 workspace using Python 3.12.16 and NumPy 2.3.5. Laptop performance must be measured separately.

## How an answer is found

1. The one source is the public [CPython help topics](https://github.com/python/cpython/blob/3.12/Lib/pydoc_data/topics.py) from the Python 3.12.16 distribution. The 79 topics were reflowed into 314 numbered pages for this edition. The text and page anchors are in reference.html. Use its displayed numbers, which are specific to this edition. The index reads the same content from pages.json. See PYTHON-LICENSE.txt. No extra private data was used.
2. A small open-source neural bigram language model learns to predict the next word from one preceding word. It uses 1,536 word IDs including an unknown token, a 32-dimensional embedding, a linear output layer and softmax. Its 99,840 parameters are trained from scratch on the reference. The six training epochs and next-token loss appear in train.log. To rebuild, run `python prepare.py` on the original CPython 3.12.16 distribution with its license file installed. It overwrites the local model and document. The app is extractive and has no free-form generation step.
3. Split the page into overlapping paragraph windows. Drop common words and use light suffix normalization. Refuse a candidate if it covers less than 42% of distinct question terms. Rank the best 12 candidates by the selected retrieval method.
4. Use the model to estimate question-word likelihood from each candidate’s mean word embedding. This equals averaging next-token logits before softmax. Combine 84% relative retrieval score and 16% relative model affinity. If no question word is in the model vocabulary, use the retrieval score alone. Display the chosen passage with whitespace and markup normalized. A refusal has no citation.

## Measurement

The 25 AI-assisted development questions in questions.tsv comprise 10 easy, 10 hard and 5 absent. The two runs vary only in retrieval. The chunker was revised during development before both final runs. The question set was used for debugging, so it is not an independent holdout. Both methods use the same model, index, threshold and scoring checklist.

| Metric | Unique term overlap | BM25 |
|---|---:|---:|
| Strict correct | 19/25 (76%) | 22/25 (88%) |
| Easy / hard / absent | 8 / 6 / 5 | 9 / 8 / 5 |
| Average warm query | 2.578 ms | 2.563 ms |
| Peak process memory | 35.73 MiB | 36.05 MiB |
| Strict answer flags | 6/25 | 3/25 |
| Off-target answers after reading the passages | 3/25 | 2/25 |
| Absent questions answered anyway | 0/5 | 0/5 |

Times cover one pass of 25 queries after initialization. Each method starts in a fresh process. Peak memory includes the Python runtime and model. The tiny speed difference is not evidence of a performance gain.

The strict scorer requires the specified page and an evidence phrase, or an abstention for an absent question. The CSV’s “unsupported” columns conservatively flag every nonempty strict miss. The separate passage review treats a valid alternative explanation as useful. In the first run Q7, Q14 and Q16 had usable alternative passages. In the second run Q14 did. A check for invented text is different from a check for wrong evidence. The system selects document excerpts, so no free-form factual sentence was generated. The more useful risk is citing a passage that fails to answer the question. That happened in 2 of the final 25 cases (2 of 20 non-refusals).

### Three strict misses to investigate

| Question | What went wrong | Next change |
|---|---|---|
| Q17, dictionary membership | Page 287 described setdefault instead of key membership. This can mislead students into using a method that changes the dictionary. | Match intent and the container type together. Add distractors for keys, values and mutation. |
| Q10, membership operators | Page 170 discussed operator precedence without naming the requested pair. | Reward passages that explicitly name both operators and add phrase matching. |
| Q14, finally on return | Page 248 correctly described the exit path. The rubric required page 179. | Accept multiple verified sources and separate citation equivalence from factual errors. |

## Campus pilot shortlist

[India Rankings 2025, University](https://www.nirfindia.org/Rankings/2025/UniversityRanking.html) provides the four 0–100 values under More Details for each institution ID in universities_raw.csv. These values were transcribed from the official table on 27 December 2026. The hand-picked sample covers 25 privately managed Indian universities including private deemed universities. It is not a national census. universities.csv is sorted by the calculated pilot score. Run campuses.py to reproduce it.

| Weight | Proxy | Why use it |
|---:|---|---|
| 40% | Research and Professional Practice (RPC) | A research partner can design evaluation questions and review failure cases. |
| 30% | Teaching, Learning and Resources (TLR) | Teaching staff and resources make a course pilot easier to support. |
| 15% | Graduation Outcomes (GO) | A proxy for the institution’s ability to follow students’ progress. |
| 15% | Outreach and Inclusivity (OI) | A reason to test access for students with varied backgrounds and connectivity. |

These are hypotheses for prioritizing interviews. No component proves AI readiness, device ownership, budget or willingness to buy. The score is 0.40 × RPC + 0.30 × TLR + 0.15 × GO + 0.15 × OI. Perception was excluded because reputation does not measure pilot capacity.

| Rank | Institution | Reason to start a conversation |
|---:|---|---|
| 1 | Manipal Academy of Higher Education | Strongest TLR in the sample at 79.44 plus RPC of 61.76. Ask for a joint teaching and research pilot. |
| 2 | BITS Pilani | Highest RPC at 63.27 and TLR of 72.16. A good candidate to evaluate retrieval errors. |
| 3 | Amrita Vishwa Vidyapeetham | TLR of 76.85 and GO of 81.91 support testing a course with learning outcomes. |
| 4 | SRM Institute of Science and Technology | GO of 82.47 with RPC of 54.56 makes a measured classroom trial plausible. |
| 5 | Vellore Institute of Technology | GO of 83.42 and RPC of 59.53 compensate for lower TLR. Its lead over KIIT is only 0.04 points after rounding. Treat both as close candidates. |

Before outreach, check for a faculty sponsor, an approved corpus, usable lab machines and a privacy review. A small change in weights may change the order.

## Materials and disclosure

Open evaluation.csv and universities.csv in a spreadsheet program. demo.mp4 contains a three-minute, synthetically narrated pitch with local outputs formatted for legibility. It is separate from a candidate introduction. See Tools_and_Pilot.pdf for the build note. ChatGPT generated the implementation, test questions, calculations, analysis, notes and video with tool execution. This prototype needs candidate review, a personal run and independent explanation before any own-work declaration. Application code is under the MIT license. The Python text retains its PSF license. NIRF data and the demonstration video are excluded from the code license.
