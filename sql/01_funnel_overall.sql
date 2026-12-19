-- Session-level funnel: of all sessions, how many reach each step?
WITH s AS (
  SELECT session_id,
         MAX(event_type = 'session_start')   AS started,
         MAX(event_type = 'product_view')    AS viewed,
         MAX(event_type = 'add_to_cart')     AS carted,
         MAX(event_type = 'checkout_start')  AS checkout,
         MAX(event_type = 'purchase')        AS purchased
  FROM events GROUP BY session_id
),
t AS (
  SELECT SUM(started) a, SUM(viewed) b, SUM(carted) c, SUM(checkout) d, SUM(purchased) e FROM s
)
SELECT '1_session_start' AS step, a AS sessions, 100.0 AS pct_of_start, NULL AS step_conversion_pct FROM t
UNION ALL SELECT '2_product_view',  b, ROUND(100.0*b/a,2), ROUND(100.0*b/a,2) FROM t
UNION ALL SELECT '3_add_to_cart',   c, ROUND(100.0*c/a,2), ROUND(100.0*c/b,2) FROM t
UNION ALL SELECT '4_checkout_start',d, ROUND(100.0*d/a,2), ROUND(100.0*d/c,2) FROM t
UNION ALL SELECT '5_purchase',      e, ROUND(100.0*e/a,2), ROUND(100.0*e/d,2) FROM t;
