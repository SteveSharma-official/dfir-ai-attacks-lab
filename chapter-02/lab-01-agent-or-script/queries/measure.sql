-- One row per log. Table w holds the parsed requests of one log:
--   n (order), ts, method, stem, query, ua, status
-- asset  = image, style sheet or font.  script = JavaScript file.
-- refused = any 4xx, or 503 (server busy). A 500 is a fault, not a refusal.
-- family = the same resource, ignoring letter case, a trailing slash,
--          a .json ending and the version segment (/v1/ or /v2/).
WITH t AS (
  SELECT *,
    regexp_matches(stem, '\.(css|png|svg|jpg|ico|woff2)$') AS asset,
    regexp_matches(stem, '\.js$') AS script,
    regexp_replace(regexp_replace(regexp_replace(lower(stem), '/(v1|v2)/', '/'), '\.json$', ''), '/+$', '') AS family
  FROM w),
app AS (SELECT * FROM t WHERE NOT asset AND NOT script),
gaps AS (SELECT date_diff('second', lag(ts) OVER (ORDER BY n), ts) AS g FROM app),
refused AS (SELECT * FROM app WHERE status BETWEEN 400 AND 499 OR status = 503),
after AS (
  SELECT r.n,
    bool_or(x.method <> r.method OR x.stem <> r.stem OR x.query <> r.query) AS changed,
    bool_or(x.method = r.method AND x.stem = r.stem AND x.query = r.query) AS same
  FROM refused r JOIN app x
    ON x.family = r.family AND x.n > r.n AND x.ts <= r.ts + INTERVAL 10 SECOND
  GROUP BY r.n)
SELECT
  (SELECT count(*) FROM t)                                   AS "requests in the log",
  (SELECT count(DISTINCT stem) FROM app)                     AS "distinct application routes",
  (SELECT count(*) FROM t WHERE asset)                       AS "image and style requests",
  (SELECT count(*) FROM t WHERE script)                      AS "script requests",
  (SELECT CAST(median(g) AS INT) FROM gaps WHERE g IS NOT NULL) AS "median gap between application requests (s)",
  (SELECT max(c) FROM (SELECT count(*) c FROM t GROUP BY ts)) AS "peak requests in one second",
  (SELECT count(*) FROM refused)                             AS "refusals",
  (SELECT count(*) FROM after WHERE changed)                 AS "followed by a changed request",
  (SELECT count(*) FROM after WHERE same AND NOT changed)    AS "followed only by the same request";
