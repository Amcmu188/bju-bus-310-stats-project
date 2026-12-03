SELECT
    l.city,
    c.cancelled_by,
    COUNT(*) AS cancellation_count
FROM cancellations AS c
JOIN trips AS t
  ON t.trip_id = c.trip_id
JOIN locations AS l
  ON l.location_id = t.pickup_location_id
WHERE t.status = 'cancelled'
GROUP BY l.city, c.cancelled_by
ORDER BY l.city, c.cancelled_by;
