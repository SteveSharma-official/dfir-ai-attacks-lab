SELECT strftime(time_created - INTERVAL 420 SECOND + INTERVAL 11 HOUR, '%H:%M:%S') AS aedt,
       event_id AS id, account, detail
FROM win WHERE computer='FS02' AND event_id IN (4663, 4719) ORDER BY time_created;
