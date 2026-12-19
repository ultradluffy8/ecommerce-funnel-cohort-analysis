# E-commerce Funnel, Cohort Retention & LTV Analysis (SQL + Python)

End-to-end product/business analytics project of the kind done by analytics teams at Google, Microsoft and Amazon:
**where do users drop off, which acquisition channels bring users who stay and pay, and what should the business do about it?**

> Data is **synthetic** (20,000 users, ~181K events, seeded for reproducibility) because real product data is private.
> The generator in `src/generate_data.py` encodes realistic behaviour (mobile converts worse, referral users retain better, retention decays), and the analysis is written exactly as it would be on a real events table.

## Business questions
1. Where in the purchase funnel do we lose the most users, and does it differ by device / channel?
2. How well do monthly signup cohorts retain over 12 months?
3. Which acquisition channel produces the best 12-month revenue per user (LTV)?
4. Which customer segments (RFM) drive revenue and who is at risk of churning?

## Key findings (from this dataset)
| # | Finding | Evidence | Recommendation |
|---|---------|----------|----------------|
| 1 | **Add-to-cart is the biggest leak**: only ~19% of product viewers add to cart (overall session→purchase = 5.2%) | `outputs/funnel_overall.png` | A/B test product page (reviews, pricing clarity, delivery estimate, sticky CTA) |
| 2 | **Mobile converts ~3.2% vs desktop ~8.4%**, and mobile is 60% of users | `outputs/conversion_by_segment.png` | Prioritise mobile checkout UX (one-tap pay, fewer form fields) |
| 3 | **Retention drops from ~32% at month 3 to ~18% at month 6** | `outputs/cohort_retention_heatmap.png` | Trigger re-engagement (email/push) at the days 30-60 window |
| 4 | **Referral users earn ~7x more 12-month revenue than social** (~$39 vs ~$5 per user) | `outputs/ltv_by_channel.png` | Shift budget from social to referral/email; judge channels on LTV, not signups |
| 5 | **"At Risk" customers (870) hold ~$110K lifetime revenue**, nearly equal to Champions | `outputs/rfm_segments.csv` | Win-back campaign for high-value lapsed customers |

*(Numbers are from the synthetic data; re-run to reproduce.)*

## Project structure
```
├── data/            # SQLite DB is generated here (git-ignored)
├── sql/             # 5 analysis queries (CTEs, window functions, NTILE)
│   ├── 01_funnel_overall.sql
│   ├── 02_funnel_by_segment.sql
│   ├── 03_cohort_retention.sql
│   ├── 04_cohort_revenue_ltv.sql
│   └── 05_repeat_purchase_rfm.sql
├── src/
│   ├── generate_data.py   # builds users + events tables
│   └── analysis.py        # runs SQL, saves CSVs, charts, summary.md
└── outputs/         # charts + result tables
```

## How to run
```bash
git clone https://github.com/<your-username>/ecommerce-funnel-cohort-analysis.git
cd ecommerce-funnel-cohort-analysis
pip install -r requirements.txt tabulate
python src/generate_data.py
python src/analysis.py
```

## Skills demonstrated
SQL (CTEs, window functions, `NTILE`, conditional aggregation, cohort date math) · funnel analysis · cohort retention · LTV · RFM segmentation · Python (pandas, matplotlib, seaborn) · turning data into recommendations.

## Methodology notes
- **Funnel** is session-level: a session counts at a step if it has that event. Step conversion = step ÷ previous step.
- **Cohort** = month of signup; a user is "active in month N" if they had ≥1 session that calendar-month offset after signup. Calendar-month offset (not 30-day windows) is used for simplicity.
- **LTV** = cumulative purchase revenue ÷ users acquired (not just buyers), per channel.
- Segment differences are descriptive; with real data I'd add significance tests (chi-square for conversion differences) and A/B test design.

## Next steps / extensions
- Streamlit or Power BI dashboard on top of `outputs/*.csv`
- Chi-square / confidence intervals on channel and device conversion gaps
- Time-to-purchase analysis and sequence (Sankey) analysis
