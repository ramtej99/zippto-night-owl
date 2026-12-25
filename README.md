# Zippto Night Owl — Data Analyst Project

**Question:** Are late-night orders making or losing money?

This project analyses Zippto orders from 3 Aug 2026 onward, with a focused since-launch analysis beginning **28 Sep 2026**. Night is defined as **00:00–04:00 IST** (hours 0, 1, 2 and 3).

## Project files

- `app.py` — Streamlit dashboard.
- `report.md` — analysis, data-quality decisions, 12 answers, experiment readout, CFO recommendation and AI-use disclosure.
- `requirements.txt` — Python dependencies.
- `cleaned_orders.csv` — add this export from your Colab session.
- `experiment_assignment.csv` — add this export from your Colab session.
- `analysis.ipynb` — download your completed Colab notebook and add it here before submission.

> **Data-sharing check:** Before making the CSV files public, confirm the competition rules permit republishing the supplied dataset or derived row-level data. If not, do not commit the CSVs to a public repository; ask the organiser how to host dashboard data safely.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

The app expects `cleaned_orders.csv` and `experiment_assignment.csv` in the same folder as `app.py`.

## Deploy

1. Push this folder to a new public GitHub repository.
2. In Streamlit Community Cloud, create an app from that repository and select `app.py`.
3. Keep the app and report links available for the competition's required review period.
4. Add the live dashboard URL and GitHub URL to your final submission.

## Key finding

Night orders contribute **-₹21.52 per order**, compared with **+₹97.17 per day order**, after rider, packaging and allocated night-store costs. Do not expand night operations uniformly; prioritise city-level cost and density fixes.

## Reproducibility notes

- Timestamps from the legacy POS source were interpreted as UTC and converted to IST; app timestamps were treated as IST.
- City names were standardised using the store dimension.
- Refund rows were retained separately and linked to their base order IDs.
- Contribution margin follows the supplied cost-sheet definition: `0.22 × (GMV − discount) + delivery fee − rider cost − packaging − allocated night-store cost`.
- Refunds are reported separately in the refund-rate analysis; they are not deducted a second time in the contribution-margin formula because the supplied cost sheet defines net revenue without a refund adjustment.
