SELECT
    (SELECT COUNT(*) FROM trips WHERE status = 'cancelled') AS cancelled_status_trips,
    (SELECT COUNT(DISTINCT trip_id) FROM cancellations) AS distinct_cancelled_trips,
    (SELECT COUNT(*) FROM cancellations) AS cancellation_records,
    (SELECT COUNT(*)
     FROM trips t
     LEFT JOIN cancellations c ON c.trip_id = t.trip_id
     WHERE t.status = 'cancelled' AND c.trip_id IS NULL) AS cancelled_missing_record,
    (SELECT COUNT(*)
     FROM cancellations c
     JOIN trips t ON t.trip_id = c.trip_id
     WHERE t.status != 'cancelled') AS cancellation_non_cancelled;
