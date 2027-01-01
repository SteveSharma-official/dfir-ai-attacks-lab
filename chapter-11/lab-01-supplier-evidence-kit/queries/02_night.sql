-- 00:00 to 06:00 AEDT on 8 March is 13:00 to 19:00 UTC on 7 March
SELECT 'our Entra' AS source, count(*) AS events FROM entra
WHERE createdDateTime BETWEEN '2027-03-07T13:00' AND '2027-03-07T19:00'
UNION ALL SELECT 'their gateway', count(*) FROM gateway
WHERE time::TIMESTAMP - INTERVAL 10 HOUR BETWEEN '2027-03-07 13:00' AND '2027-03-07 19:00';
SELECT createdDateTime, userPrincipalName AS user, ipAddress, mfaResult FROM entra
WHERE createdDateTime BETWEEN '2027-03-07T13:00' AND '2027-03-07T19:00';
