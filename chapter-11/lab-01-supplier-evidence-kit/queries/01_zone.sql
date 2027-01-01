-- What zone is the gateway log in? Pair its tunnels with our portal sign-ins
SELECT count(*) AS pairs,
       min(date_diff('second', e.createdDateTime::TIMESTAMPTZ AT TIME ZONE 'UTC', g.time::TIMESTAMP)) AS min_s,
       max(date_diff('second', e.createdDateTime::TIMESTAMPTZ AT TIME ZONE 'UTC', g.time::TIMESTAMP)) AS max_s
FROM gateway g JOIN entra e
  ON e.userPrincipalName = g.user || '@brindlecourt.example' AND e.ipAddress = g.source_ip
 AND e.createdDateTime[1:10] = strftime(g.time::TIMESTAMP - INTERVAL 10 HOUR, '%Y-%m-%d');
