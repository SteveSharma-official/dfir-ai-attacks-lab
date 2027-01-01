SET VARIABLE fs02_offset = INTERVAL 420 SECOND;
CREATE OR REPLACE VIEW timeline AS
SELECT CASE WHEN computer='FS02' THEN time_created - getvariable('fs02_offset')
            ELSE time_created END AS utc,
       time_created AS recorded, computer AS host, event_id, account,
       coalesce(target, detail) AS what, detail, src_ip, logon_id
FROM win;
SELECT strftime(utc + INTERVAL 11 HOUR, '%H:%M:%S.%g') AS aedt,
       strftime(recorded + INTERVAL 11 HOUR, '%H:%M:%S') AS as_recorded,
       host, event_id AS id, account,
       CASE event_id WHEN 4776 THEN 'NTLM validation' WHEN 4624 THEN 'network logon'
         WHEN 4688 THEN split_part(detail,' ',1) WHEN 4698 THEN 'task created' END AS what
FROM timeline
WHERE utc BETWEEN '2027-03-07 15:37:58' AND '2027-03-07 15:38:03'
ORDER BY utc;
