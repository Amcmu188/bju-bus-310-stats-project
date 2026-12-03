SELECT
    t.trip_id,
    t.status,
    l.location_id,
    l.zone_name,
    l.city
FROM trips AS t
JOIN locations AS l
  ON l.location_id = t.pickup_location_id;
