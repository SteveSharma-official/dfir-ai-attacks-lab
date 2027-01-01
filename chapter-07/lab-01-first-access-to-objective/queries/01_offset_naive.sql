-- Naive: match on account only, within 15 minutes
SELECT count(*) AS pairs,
       round(min(date_diff('millisecond', d.time_created, f.time_created))/1000.0, 1) AS min_s,
       round(median(date_diff('millisecond', d.time_created, f.time_created))/1000.0, 1) AS median_s,
       round(max(date_diff('millisecond', d.time_created, f.time_created))/1000.0, 1) AS max_s
FROM win f JOIN win d
  ON d.computer='DC01' AND d.event_id=4776 AND d.account=f.account
 AND abs(date_diff('second', d.time_created, f.time_created)) <= 900
WHERE f.computer='FS02' AND f.event_id=4624;
