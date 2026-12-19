-- Monthly signup cohorts: % of each cohort active (>=1 session) in month N after signup.
WITH activity AS (
  SELECT DISTINCT e.user_id,
         strftime('%Y-%m', u.signup_date) AS cohort,
         (CAST(strftime('%Y', e.event_ts) AS INT) - CAST(strftime('%Y', u.signup_date) AS INT)) * 12
       + (CAST(strftime('%m', e.event_ts) AS INT) - CAST(strftime('%m', u.signup_date) AS INT)) AS month_n
  FROM events e JOIN users u USING (user_id)
  WHERE e.event_type = 'session_start'
),
sizes AS (SELECT strftime('%Y-%m', signup_date) AS cohort, COUNT(*) AS cohort_size FROM users GROUP BY 1)
SELECT a.cohort, s.cohort_size, a.month_n,
       COUNT(DISTINCT a.user_id) AS active_users,
       ROUND(100.0 * COUNT(DISTINCT a.user_id) / s.cohort_size, 1) AS retention_pct
FROM activity a JOIN sizes s USING (cohort)
WHERE a.month_n BETWEEN 0 AND 12
GROUP BY a.cohort, a.month_n ORDER BY a.cohort, a.month_n;
