-- The wrong way: adding up the people column counts some patients twice.
SELECT sum(i.people::INT) AS rows_added_up
FROM inventory i JOIN (SELECT DISTINCT object_key FROM reads
  WHERE operation = 'GetBlob' AND status = '200' AND caller_ip = '198.51.100.23') r USING (object_key);
