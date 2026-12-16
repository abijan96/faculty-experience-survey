# Faculty experience survey: design, synthetic data and dashboard

A survey design case study for a private research university: design a faculty experience survey, research what drives faculty retention, and plan the analyses the results would support.

**All data here is synthetic.** `generate_survey_data.py` creates it with a fixed random seed. No real survey responses are included.

## What's here

| File | What it is |
|---|---|
| `survey_instrument_and_analysis_plan.txt` | The full deliverable: survey questions with annotations, background research summary, analytical opportunities, and up to 10 planned analyses |
| `generate_survey_data.py` | Generates 487 realistic responses (about a 40% response rate from 1,200 faculty), weighted by college, rank, appointment type and tenure |
| `dashboard/` | A browser dashboard (Chart.js, D3, PapaParse) that reads the synthetic CSV and charts the planned analyses |

## Planned analyses

Ten are planned, including satisfaction by college with confidence intervals, retention-risk drivers through regression on intent to leave, workload by discipline, employee Net Promoter Score by college, and an intersectional belonging analysis.

## Run it

```
pip install pandas numpy
python generate_survey_data.py   # writes dashboard/faculty_survey_data.csv
# then serve the dashboard folder, for example:
cd dashboard && python -m http.server 8000
```

Open http://localhost:8000.

Tools: Python (pandas, NumPy), JavaScript (Chart.js, D3).

## Licence

The code is under the MIT licence (see LICENSE). The licence covers the code only, not the data.
