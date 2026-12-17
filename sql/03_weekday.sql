-- Monday=1, Sunday=7 (local Chicago wall-clock).
SELECT weekday, rider_type, COUNT(*) AS trips,
       ROUND(AVG(duration_seconds) / 60.0, 4) AS avg_minutes
FROM rides
GROUP BY weekday, rider_type
ORDER BY weekday, rider_type;
