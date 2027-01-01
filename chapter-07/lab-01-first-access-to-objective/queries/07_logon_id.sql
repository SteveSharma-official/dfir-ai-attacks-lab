SELECT strftime(r.time_created + INTERVAL 11 HOUR, '%H:%M:%S.%g') AS aedt, r.account,
       l.src_ip, r.logon_id, r.detail AS right_used
FROM win r JOIN win l
  ON l.computer=r.computer AND l.logon_id=r.logon_id AND l.event_id=4624
WHERE r.computer='DC01' AND r.event_id=4662 ORDER BY r.time_created;
