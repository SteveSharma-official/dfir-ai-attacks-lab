SELECT time_utc, 'sign-in' AS plane, application AS what, ip, result FROM signins WHERE "user" LIKE 'r.singh%'
UNION ALL SELECT time_utc, 'control', operation, ip, status FROM activity WHERE caller LIKE 'r.singh%'
UNION ALL SELECT time_utc, 'data', operation || ' ' || object_key, caller_ip, status FROM reads
  WHERE requester LIKE 'r.singh%' OR caller_ip = '198.51.100.23'
ORDER BY time_utc;
