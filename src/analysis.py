"""Run the SQL files against the SQLite DB, save CSVs + charts, and write outputs/summary.md."""
import sqlite3, pathlib
import pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt, seaborn as sns

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"; OUT.mkdir(exist_ok=True)
con = sqlite3.connect(ROOT / "data" / "ecommerce.db")
q = lambda f: pd.read_sql((ROOT / "sql" / f).read_text(), con)
sns.set_theme(style="whitegrid")

# 1. Overall funnel
f = q("01_funnel_overall.sql"); f.to_csv(OUT / "funnel_overall.csv", index=False)
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.barh(f["step"][::-1], f["sessions"][::-1], color=sns.color_palette("Blues_r", len(f))[::-1])
for i, (s, p) in enumerate(zip(f["sessions"][::-1], f["pct_of_start"][::-1])):
    ax.text(s, i, f"  {s:,.0f} ({p:.1f}%)", va="center")
ax.set_title("Session funnel: where do we lose users?"); ax.set_xlim(0, f["sessions"].max() * 1.25)
plt.tight_layout(); plt.savefig(OUT / "funnel_overall.png", dpi=150); plt.close()

# 2. Segmented funnel
seg = q("02_funnel_by_segment.sql"); seg.to_csv(OUT / "funnel_by_segment.csv", index=False)
agg = seg.groupby("channel").apply(lambda d: (d.session_conversion * d.sessions).sum() / d.sessions.sum()).sort_values()
dev = seg.groupby("device").apply(lambda d: (d.session_conversion * d.sessions).sum() / d.sessions.sum()).sort_values()
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
agg.plot.barh(ax=axes[0], color="#2a6fdb"); axes[0].set_title("Session conversion % by channel")
dev.plot.barh(ax=axes[1], color="#e07b39"); axes[1].set_title("Session conversion % by device")
plt.tight_layout(); plt.savefig(OUT / "conversion_by_segment.png", dpi=150); plt.close()

# 3. Cohort retention heatmap
c = q("03_cohort_retention.sql"); c.to_csv(OUT / "cohort_retention.csv", index=False)
pv = c.pivot(index="cohort", columns="month_n", values="retention_pct")
plt.figure(figsize=(11, 6))
sns.heatmap(pv, annot=True, fmt=".0f", cmap="YlGnBu", cbar_kws={"label": "% active"})
plt.title("Monthly cohort retention (% of signup cohort active in month N)")
plt.tight_layout(); plt.savefig(OUT / "cohort_retention_heatmap.png", dpi=150); plt.close()

# 4. LTV by channel
l = q("04_cohort_revenue_ltv.sql"); l.to_csv(OUT / "ltv_by_channel.csv", index=False)
plt.figure(figsize=(8, 4.5))
sns.lineplot(data=l, x="month_n", y="cumulative_ltv", hue="channel", marker="o")
plt.title("Cumulative revenue per acquired user, by channel"); plt.xlabel("Months since signup")
plt.tight_layout(); plt.savefig(OUT / "ltv_by_channel.png", dpi=150); plt.close()

# 5. RFM
r = q("05_repeat_purchase_rfm.sql"); r.to_csv(OUT / "rfm_segments.csv", index=False)

# Summary
m3 = c[c.month_n == 3].retention_pct.mean(); m6 = c[c.month_n == 6].retention_pct.mean()
worst = f.iloc[1:].sort_values("step_conversion_pct").iloc[0]
summary = f"""# Auto-generated summary
- Overall session -> purchase conversion: {f.iloc[-1].pct_of_start:.2f}%
- Biggest step drop-off: {worst.step} (step conversion {worst.step_conversion_pct:.1f}%)
- Best channel (session conv.): {agg.index[-1]} ({agg.iloc[-1]:.2f}%); worst: {agg.index[0]} ({agg.iloc[0]:.2f}%)
- Best device: {dev.index[-1]} ({dev.iloc[-1]:.2f}%); worst: {dev.index[0]} ({dev.iloc[0]:.2f}%)
- Avg cohort retention: month 3 = {m3:.1f}%, month 6 = {m6:.1f}%
- 12-month LTV by channel: {l[l.month_n==l.groupby('channel').month_n.transform('max')].set_index('channel').cumulative_ltv.round(1).to_dict()}

## Funnel
{f.to_markdown(index=False)}

## RFM segments
{r.to_markdown(index=False)}
"""
(OUT / "summary.md").write_text(summary); print(summary)
