SELECT
    COUNT(*) AS completed_trip_count,
    AVG(amount) AS mean_fare,
    COUNT(*) - 1 AS sample_degrees_of_freedom
FROM payments
WHERE amount IS NOT NULL;
