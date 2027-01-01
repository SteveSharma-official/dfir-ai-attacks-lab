SELECT strftime(time_created + INTERVAL 11 HOUR, '%H:%M:%S.%g') AS aedt, computer AS host,
       event_id AS id, account,
       CASE event_id WHEN 4769 THEN 'ticket for ' || target
            ELSE split_part(detail,' ',1) END AS what
FROM win WHERE time_created BETWEEN '2027-03-07 15:26:05' AND '2027-03-07 15:26:06'
ORDER BY time_created;
