SELECT regexp_extract(path, '[^\\]+$') AS file, size,
       strftime(si_created - INTERVAL 420 SECOND + INTERVAL 11 HOUR, '%H:%M:%S') AS created_aedt
FROM mft WHERE path LIKE '%stage%' ORDER BY si_created;
