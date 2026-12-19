-- RFM-style customer segmentation using NTILE quintiles.
WITH base AS (
  SELECT user_id,
         CAST(julianday('2026-06-30') - julianday(MAX(event_ts)) AS INT) AS recency_days,
         COUNT(*) AS frequency, ROUND(SUM(revenue),2) AS monetary
  FROM events WHERE event_type = 'purchase' GROUP BY user_id
),
scored AS (
  SELECT *, NTILE(5) OVER (ORDER BY recency_days DESC) AS r,
            NTILE(5) OVER (ORDER BY frequency)         AS f,
            NTILE(5) OVER (ORDER BY monetary)          AS m
  FROM base
)
SELECT CASE WHEN r>=4 AND f>=4 THEN 'Champions'
            WHEN r>=3 AND f>=3 THEN 'Loyal'
            WHEN r>=4 AND f<=2 THEN 'New / Promising'
            WHEN r<=2 AND f>=3 THEN 'At Risk'
            WHEN r<=2 AND f<=2 THEN 'Lost'
            ELSE 'Needs Attention' END AS segment,
       COUNT(*) AS customers, ROUND(AVG(monetary),2) AS avg_revenue,
       ROUND(SUM(monetary),0) AS total_revenue
FROM scored GROUP BY segment ORDER BY total_revenue DESC;
