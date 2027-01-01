SELECT strftime(time_closed - to_milliseconds(duration_ms) + INTERVAL 11 HOUR, '%H:%M:%S') AS opened,
       strftime(time_closed + INTERVAL 11 HOUR, '%H:%M:%S') AS closed,
       client_ip, bytes_from_client AS bytes_up
FROM proxy WHERE host='objects.storage-sink.example' ORDER BY opened;
SELECT 'proxy' AS source, round(sum(bytes_from_client)/1e9, 2) AS gb_up
FROM proxy WHERE host='objects.storage-sink.example'
UNION ALL SELECT 'firewall', round(sum(bytes_sent)/1e9, 2) FROM flows WHERE dst_ip='198.51.100.88'
UNION ALL SELECT 'staged on FS02', round(sum(size)/1e9, 2) FROM mft WHERE path LIKE '%ex.7z.%';
