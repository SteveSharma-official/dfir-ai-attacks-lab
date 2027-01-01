-- Exact key: the source port is in both the FS02 logon and the firewall flow
CREATE OR REPLACE VIEW pairs AS
SELECT f.time_created AS fs02_time, w.start_time AS fw_time, f.account, f.src_ip, f.src_port,
       date_diff('millisecond', w.start_time, f.time_created)/1000.0 AS diff_s
FROM win f JOIN flows w
  ON w.src_ip=f.src_ip AND w.src_port=f.src_port AND w.dst_port=445
 AND abs(date_diff('second', w.start_time, f.time_created)) <= 900
WHERE f.computer='FS02' AND f.event_id=4624;
SELECT count(*) AS pairs, round(min(diff_s),3) AS min_s,
       round(median(diff_s),3) AS median_s, round(max(diff_s),3) AS max_s FROM pairs;
