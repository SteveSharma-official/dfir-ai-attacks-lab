COPY (SELECT strftime(utc, '%Y-%m-%dT%H:%M:%S.%g+00:00') AS datetime,
             'Event time, clock corrected' AS timestamp_desc,
             concat_ws(' ', host, event_id, account, what) AS message,
             recorded AS time_as_recorded, host
      FROM timeline ORDER BY utc) TO 'timesketch.csv' (HEADER);
