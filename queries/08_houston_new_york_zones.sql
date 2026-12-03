SELECT
    l.location_id,
    l.city,
    l.zone_name,
    COUNT(*) AS trip_requests,
    SUM(CASE WHEN t.status = 'cancelled' THEN 1 ELSE 0 END) AS cancelled_trips,
    100.0 * SUM(CASE WHEN t.status = 'cancelled' THEN 1 ELSE 0 END) / COUNT(*) AS cancellation_rate_pct
FROM trips AS t
JOIN locations AS l
  ON l.location_id = t.pickup_location_id
WHERE l.city IN ('Houston', 'New York')
GROUP BY l.location_id, l.city, l.zone_name
ORDER BY l.city, l.zone_name;
