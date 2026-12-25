# Zippto Night Owl — Analysis Report
**Full Competition Report:** [Download / View Zippto Night Owl Final Report](reports/Zippto_Night_Owl_Final_Report.pdf)

**Live Dashboard:** https://nightowl-zippto.streamlit.app/

**Project Notebook:** [Analyse.ipynb](notebooks/Analyse.ipynb)

## Executive summary

**Decision:** Do not expand late-night operations uniformly. Night orders are in demand and have strong repeat behaviour, but current night unit economics are negative after rider, packaging and allocated night-store costs.

- Night contribution margin: **−₹21.52/order**; day: **+₹97.17/order**.
- Night operations generated **−₹6,31,513** total contribution over the since-launch analysis period.
- Hyderabad (**−₹52.14/order**) and Gurugram (**−₹50.65/order**) are the weakest night markets.
- Night orders are **16.89%** of since-launch delivered orders; **85.72%** of night customers placed at least two night orders.
- Free delivery increased night orders per assigned user by **14.85%**, but worsened contribution per order from **−₹8.29** in control to **−₹32.93** in treatment.

## Definitions and scope

- Full dataset starts 3 Aug 2026.
- Since-launch analysis begins **28 Sep 2026 00:00 IST**.
- Night means orders placed from **00:00 through 03:59 IST** (hour 0–3); all other hours are Day.
- Core operating analysis uses cleaned, non-test, delivered orders.
- Refund records are separate negative rows and are linked to their base order IDs for refund reporting.
- Store fixed cost is allocated across night-enabled store-nights, including nights with no orders.

## M1 — Data quality

| Issue | Rows / impact | Treatment |
|---|---:|---|
| Duplicate order IDs | 3,702 excess rows removed | One row per order ID; app record preferred when duplicated across sources |
| Test orders | 900 removed after deduplication | Excluded from operating analysis |
| City spelling / naming variants | 102,359 row-level exact mismatches against store city | Standardised using `store_id` → canonical `stores.city`; 0 missing mappings |
| UTC timestamps | 102,224 legacy POS rows | Converted UTC to IST; app timestamps treated as IST |
| Refund records | 10,005 unique refund rows retained after deduplication | Kept as separate negative rows and linked to base order ID |
| Duplicate IDs remaining | 0 | Verified after cleaning |
| Missing IST timestamps | 0 | Verified after timestamp conversion |

Reconciliation:
- Raw rows: 340,249
- After duplicate removal: 336,547
- After test exclusion: 335,647
- Clean delivered orders: 316,981

The city mismatch figure is a row-level exact-string comparison against the store dimension, not a count of distinct orders.

## M2 — Unit economics

Contribution margin follows the supplied cost-sheet definition:

`Net revenue = 22% × (GMV − discount) + delivery fee`

`Contribution margin = net revenue − rider cost − packaging cost − allocated night-store cost`

Refunds are reported separately in the refund-rate analysis. They are not deducted a second time from contribution margin because the supplied cost-sheet formula does not specify a refund adjustment. This is an explicit modelling assumption.

| Period | Orders | Net revenue | Rider cost | Packaging | Night store cost | Total contribution | CM/order |
|---|---:|---:|---:|---:|---:|---:|---:|
| Day | 144,383 | ₹2,00,67,264.76 | ₹50,26,270 | ₹10,10,681 | ₹0 | ₹1,40,30,313.76 | ₹97.17 |
| Night | 29,343 | ₹33,36,581.57 | ₹17,01,894 | ₹2,05,401 | ₹20,60,800 | −₹6,31,513.43 | −₹21.52 |

Night fixed-store allocation: **16 night-enabled stores × 56 calendar nights × ₹2,300 = ₹20,60,800**. This includes store-nights with zero orders.

### Night contribution by city

| City | Night orders | Night contribution / order |
|---|---:|---:|
| Bengaluru | 10,070 | −₹1.77 |
| Mumbai | 8,973 | −₹9.41 |
| Gurugram | 5,239 | −₹50.65 |
| Hyderabad | 5,061 | −₹52.14 |

Hyderabad has the most negative night contribution per order. Hyderabad and Gurugram account for most of the night contribution loss.

## M3 — Answers to the 12 business questions

| # | Question | Answer |
|---:|---|---|
| 1 | Cleaned delivered order count, all 16 weeks | **316,981** |
| 2 | Net GMV by city since launch | Bengaluru **₹3,21,23,771.74**; Mumbai **₹2,91,64,027.49**; Gurugram **₹1,70,17,372.66**; Hyderabad **₹1,68,15,852.52** |
| 3 | Night order share since launch | **16.89%** |
| 4 | Night / Day AOV | Night **₹475.08**; Day **₹575.30** |
| 5 | Night / Day on-time rate | Night **80.31%**; Day **66.58%** |
| 6 | Night / Day contribution margin per order | Night **−₹21.52**; Day **₹97.17** |
| 7 | City with worst night CM/order | **Hyderabad, −₹52.14** |
| 8 | Night repeat rate | **85.72%** (7,687 of 8,968 night customers had 2+ night orders) |
| 9 | Night / Day refund rate | Night **2.72%**; Day **1.81%** |
| 10 | Duplicate rows removed | **3,702** excess rows |
| 11 | Raw UTC timestamp rows | **102,224** |
| 12 | Free-delivery experiment lift | **+14.85%** night orders per assigned user; statistically significant |

## M4 — Free-delivery experiment

| Metric | Control | Free delivery |
|---|---:|---:|
| Assigned users | 20,902 | 21,098 |
| Users with night orders | 4,426 | 4,542 |
| Night orders | 13,589 | 15,754 |
| Night orders / assigned user | 0.6501 | 0.7467 |
| Night-order conversion | 21.175% | 21.528% |
| Night AOV | ₹474.54 | ₹475.54 |
| Contribution / night order | −₹8.29 | −₹32.93 |
| Contribution / assigned user | −₹5.39 | −₹24.59 |

- Relative lift in night orders per assigned user: **14.85%**.
- Difference: **0.0966** orders per assigned user.
- 95% confidence interval: **0.0670 to 0.1262**.
- Welch-test p-value: **1.66 × 10⁻¹⁰**.
- The city-level assignment distribution showed no statistically significant imbalance (p = 0.4925). However, a complete baseline-covariate balance assessment was not completed. Therefore, randomisation appears balanced on the observed city dimension, but full baseline balance cannot be conclusively established.
- The lift is primarily frequency-led: conversion changed only from 21.175% to 21.528%.
- The weekly treatment-control gap narrowed over the observed weeks and reached near parity in the final week. This is consistent with possible novelty-effect attenuation, but does not prove novelty decay.
- Commercial interpretation: the promotion increases night order frequency but makes unit economics materially worse. Do not roll it out broadly without a redesigned offer and incremental-margin guardrails.

## M5 — Dashboard

Live dashboard: https://nightowl-zippto.streamlit.app/

The Streamlit dashboard provides an interactive view of Zippto's since-launch grocery delivery performance.

Dashboard features

KPI cards for total orders, GMV, AOV, contribution margin per order, night order share, on-time delivery and night repeat rate.

Filters for city, week, hour band and experiment group.

Night-versus-Day performance comparison.

City-wise contribution-margin analysis.

Weekly order trend visualisation.

Order-level and customer-level drill-down.

Experiment performance view, with overall assigned-user denominators retained.

Experiment filter limitation: Overall experiment comparisons should be interpreted with All Cities selected unless the assigned-user denominator and night-order population are both filtered using reliable customer-city mapping.

The dashboard is intended for interactive exploration. Final reported figures in this document are based on the validated notebook calculations and cleaned analysis dataset.

## M6 — CFO recommendation

**Recommendation: Do not expand night operations uniformly.**

1. Day orders earn **₹97.17 contribution per order**, while night orders lose **₹21.52** after rider, packaging and allocated store costs.
2. Night losses vary sharply by city: Hyderabad **−₹52.14/order** and Gurugram **−₹50.65/order**, versus Bengaluru **−₹1.77/order**.
3. Night demand is real (**16.89%** of orders; **85.72%** repeat), but free delivery lifts frequency by **14.85%** while worsening contribution per order to **−₹32.93**.

**Actions:** pause blanket expansion; investigate rider cost, store utilisation and order density in Hyderabad and Gurugram; prioritise controlled optimisation in Bengaluru; avoid unrestricted free delivery; run targeted tests with incremental contribution margin as the primary guardrail.

**Risks:** night fixed costs are material; repeat behaviour does not guarantee profitability; promotional lift may fade; refunds are analysed separately from the supplied contribution formula.

## M7 — AI-use and judgement disclosure

AI assistance was used to accelerate code structure, cleaning workflow, contribution-margin calculations, experiment analysis and dashboard development. The analysis was checked against raw row counts, duplicate IDs, timestamp-source rules, city-to-store mappings, refund linkage, cost-sheet arithmetic and experiment outputs.

One AI-generated step initially used an incorrect ZIP path and referenced a variable before it was defined. The issue was caught by checking the actual Colab files and execution state, then corrected. A dashboard filter interaction was also reviewed and adjusted so comparison views remained interpretable. AI output was treated as a draft, not as evidence; calculations and assumptions were verified before reporting.

## Limitations

- Refunds are not subtracted from contribution margin because the supplied cost-sheet definition does not specify that adjustment; refund rates are shown separately.
- A complete experiment baseline-covariate balance assessment was not completed.
- Weekly lift attenuation is suggestive, not proof of a novelty effect.
- Results depend on the supplied rider-cost schedule and fixed night-store cost assumptions.
- City-filtered experiment comparisons should not be interpreted unless both assigned users and night orders use the same verified city population.
- The four-week demand forecast is a planning estimate. The supplied dataset does not provide verified actuals for the complete forecast window, so out-of-sample forecast accuracy cannot be confirmed.
