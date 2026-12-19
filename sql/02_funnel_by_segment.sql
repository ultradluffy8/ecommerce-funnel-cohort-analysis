-- Funnel segmented by acquisition channel and device. Swap `u.channel` for `u.device` to re-cut.
WITH s AS (
  SELECT e.session_id, u.channel, u.device,
         MAX(event_type = 'product_view')   AS viewed,
         MAX(event_type = 'add_to_cart')    AS carted,
         MAX(event_type = 'checkout_start') AS checkout,
         MAX(event_type = 'purchase')       AS purchased
  FROM events e JOIN users u USING (user_id)
  GROUP BY e.session_id
)
SELECT channel, device,
       COUNT(*)                                   AS sessions,
       ROUND(100.0*SUM(viewed)/COUNT(*),1)        AS view_rate,
       ROUND(100.0*SUM(carted)/SUM(viewed),1)     AS view_to_cart,
       ROUND(100.0*SUM(checkout)/SUM(carted),1)   AS cart_to_checkout,
       ROUND(100.0*SUM(purchased)/SUM(checkout),1)AS checkout_to_purchase,
       ROUND(100.0*SUM(purchased)/COUNT(*),2)     AS session_conversion
FROM s GROUP BY channel, device
ORDER BY session_conversion DESC;
