-- A floor and a ceiling. Counts distinct people, not rows.
WITH ok_reads AS (
  SELECT DISTINCT object_key FROM reads
  WHERE operation = 'GetBlob' AND status IN ('200', '206') AND caller_ip = '198.51.100.23'),
confirmed AS (
  SELECT DISTINCT c.person FROM contents c JOIN inventory i USING (obj) JOIN ok_reads r USING (object_key)),
reachable AS (SELECT DISTINCT person FROM contents)
SELECT (SELECT count(*) FROM confirmed) AS confirmed_people,
       (SELECT count(*) FROM reachable) AS reachable_people;
