SELECT time_utc, caller, operation FROM activity WHERE operation LIKE '%diagnosticSettings%' ORDER BY time_utc;
