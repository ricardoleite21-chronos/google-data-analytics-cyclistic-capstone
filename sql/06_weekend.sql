SELECT rider_type, SUM(weekend) AS weekend_trips, COUNT(*) AS trips,
       ROUND(100.0 * SUM(weekend) / COUNT(*), 4) AS weekend_share_pct
FROM rides
GROUP BY rider_type
ORDER BY rider_type;
