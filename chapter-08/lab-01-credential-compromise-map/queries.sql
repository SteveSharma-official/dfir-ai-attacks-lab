-- Run with: python run.py query <name>
-- name: replication
SELECT record, time_utc, SubjectUserName, SubjectLogonId, Properties_short
FROM ev WHERE EventID = 4662 AND SubjectUserName NOT LIKE '%$' ORDER BY time_utc;
-- name: tickets
SELECT substr(time_utc, 1, 16) AS minute_utc, TargetUserName, IpAddress,
       count(DISTINCT ServiceName) AS services, group_concat(DISTINCT TicketEncryptionType) AS etypes
FROM ev WHERE EventID = 4769
GROUP BY minute_utc, TargetUserName, IpAddress HAVING services >= 3 ORDER BY minute_utc;
-- name: logons
SELECT r.record AS event_4662, l.record AS event_4624, l.TargetUserName, l.IpAddress, l.LogonType
FROM ev r JOIN ev l ON l.EventID = 4624 AND l.TargetLogonId = r.SubjectLogonId
                   AND l.host = r.host AND r.SubjectLogonId <> '0x0'
WHERE r.EventID = 4662 AND r.SubjectUserName NOT LIKE '%$' ORDER BY r.time_utc;
-- name: accounts
SELECT record, time_utc, host, EventID, coalesce(TargetUserName, SubjectUserName) AS account,
       coalesce(IpAddress, TaskName, ObjectName, CommandLine) AS detail
FROM ev WHERE time_utc >= '2027-03-07T15:00' AND time_utc < '2027-03-07T16:00' ORDER BY time_utc;
