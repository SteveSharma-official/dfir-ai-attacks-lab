SELECT g.user, a.organisation, count(*) AS sessions,
       min(g.time)[1:10] AS first_seen, max(g.time)[1:10] AS last_seen
FROM gateway g JOIN access_list a ON a.account = g.user
WHERE g.geo <> 'AU' GROUP BY ALL ORDER BY 1;
