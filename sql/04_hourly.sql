SELECT hour, rider_type, COUNT(*) AS trips,
       ROUND(AVG(duration_seconds) / 60.0, 4) AS avg_minutes
FROM rides
GROUP BY hour, rider_type
ORDER BY hour, rider_type;
