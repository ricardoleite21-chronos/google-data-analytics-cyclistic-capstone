-- Trips, not distinct customers. Weighted averages use duration in seconds.
SELECT rider_type, COUNT(*) AS trips,
       ROUND(AVG(duration_seconds) / 60.0, 4) AS avg_minutes,
       SUM(duration_seconds) AS total_seconds,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 4) AS trip_share_pct
FROM rides
GROUP BY rider_type
ORDER BY rider_type;
