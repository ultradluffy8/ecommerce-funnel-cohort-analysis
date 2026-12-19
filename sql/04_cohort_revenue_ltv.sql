-- Cumulative revenue per acquired user (LTV curve) by acquisition channel, using a window function.
WITH rev AS (
  SELECT u.channel,
         (CAST(strftime('%Y', e.event_ts) AS INT) - CAST(strftime('%Y', u.signup_date) AS INT)) * 12
       + (CAST(strftime('%m', e.event_ts) AS INT) - CAST(strftime('%m', u.signup_date) AS INT)) AS month_n,
         SUM(e.revenue) AS revenue
  FROM events e JOIN users u USING (user_id)
  WHERE e.event_type = 'purchase' GROUP BY 1, 2
),
sizes AS (SELECT channel, COUNT(*) AS n FROM users GROUP BY channel)
SELECT r.channel, r.month_n,
       ROUND(SUM(r.revenue) OVER (PARTITION BY r.channel ORDER BY r.month_n) / s.n, 2) AS cumulative_ltv
FROM rev r JOIN sizes s USING (channel)
WHERE r.month_n BETWEEN 0 AND 12 ORDER BY r.channel, r.month_n;
