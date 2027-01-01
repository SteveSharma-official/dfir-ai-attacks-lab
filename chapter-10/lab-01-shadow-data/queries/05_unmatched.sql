-- Successful reads with no inventory entry would be dropped by the join. This must return 0.
SELECT count(*) AS unmatched_reads FROM reads r LEFT JOIN inventory i USING (object_key)
WHERE r.operation = 'GetBlob' AND r.status = '200' AND i.obj IS NULL;
