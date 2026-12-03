WITH zone_stats AS (
    SELECT
        l.location_id,
        l.city,
        l.zone_name,
        COUNT(*) AS trip_requests,
        SUM(CASE WHEN t.status = 'cancelled' THEN 1 ELSE 0 END) AS cancelled_trips
    FROM trips AS t
    JOIN locations AS l
      ON l.location_id = t.pickup_location_id
    GROUP BY l.location_id, l.city, l.zone_name
)
SELECT
    *,
    100.0 * cancelled_trips / trip_requests AS cancellation_rate_pct
FROM zone_stats
ORDER BY cancellation_rate_pct DESC
LIMIT 1;
