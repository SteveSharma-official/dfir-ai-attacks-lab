SELECT t.time_utc[1:10] AS sent, t.job, t.file, t.rows, r.classification AS register_says
FROM transfers t LEFT JOIN register r ON t.file = r.dataset || '.csv'
ORDER BY t.time_utc;
