# Case Facts (spoilers)

One reference for everyone who edits a lab or a chapter. Every exhibit must agree with this page. `tests/test_repository.py` checks for names and addresses that earlier drafts used.

Case VCHG-2027-014. All of it is invented. AEDT is UTC+11, so the night of 8 March falls on 7 March in UTC.

## Who and where
| Thing | Value |
|---|---|
| Supplier engineer's account | r.singh@brindlecourt.example, normally from 192.0.2.44 |
| PRE01, reporting server | 10.20.30.21. The application pool runs as svc-report |
| FS02, file server | 10.20.30.12. Clock is 420 seconds fast |
| DC01 and DC02 | 10.20.10.10 and 10.20.10.11 |
| PXY01, web proxy | 10.20.10.50 |
| SYNC01, directory synchronisation | 10.20.10.15, account MSOL_4f2a9c1b7d3e |
| Address that signed in as the supplier | 198.51.100.23 |
| Address that mapped PRE01 | 203.0.113.77 |
| Address that received data | 198.51.100.88 |
| Address of the late application sign-in | 203.0.113.88 |

## Timeline
| AEDT | Event | Labs |
|---|---|---|
| Thu 4 Mar 14:12 | Call to the service desk. Method removed 14:19, new one registered 14:21:40 from 203.0.113.77 | 11, 12, 18 |
| Mon 8 Mar 02:07:14 | Supplier account signs in with the new method | 7, 10 to 14, 18 |
| 02:09 to 02:13:59 | 412 routes requested on PRE01 | 2, 7, 18 |
| 02:14:02 | First commands on PRE01. 02:14:41: i7.txt is written | 7, 13 to 15, 17, 18 |
| 02:16 to 02:27 | Eleven minutes missing from the external agent's trace | 13, 14, 15, 18 |
| 02:21:33 | web.config read: svc-report password and an application secret | 7, 8, 17 |
| 02:26:05 | Six RC4 service tickets in 355 ms | 7, 8, 17 |
| 02:29:44 | Application secret used (late evidence) | 18 |
| 02:31:08 | svc-backup uses replication rights from PRE01 | 7, 8, 17, 18 |
| 02:37:58 | svc-backup logs on to FS02. 02:38:02: task IdxSync is created | 6, 7, 8 |
| 02:40:00 | Certificate k-7f3a added to ReportSync Connector | 16, 18 |
| 02:41:20 | Storage key listed by the supplier account. Logged reads from 02:45 | 10 |
| 02:44:11 | Patient extract read on FS02 | 7, 8 |
| 02:47 to 02:58 | File read auditing on FS02 and read logging on cloud storage are both off | 6, 7, 10, 13 to 15, 18 |
| 02:48 to 03:03 | Eight archive parts, 6.4 GB, are written on FS02 | 6, 7, 15, 18 |
| 03:11 to 03:17 | 2.1 GB is sent in three connections | 7, 15, 18 |
| 03:20 | First alert, on PRE01 | 5, 14 |
| 07:40 | PRE01 rebooted; its memory is lost. 08:15: FS02 memory captured | 3 to 6, 14 |
| Tue 9 Mar 10:05 | ROSTER-AI writes a staff contact file to the supplier share | 13, 14, 18 |
| Wed 10 Mar 16:30 | Extortion email: "all patients, 6.4 GB" | 1, 3, 18 |
| Thu 18 Mar | Incident declared closed | 16, 18 |
| Sun 21 Mar 04:50 | ReportSync Connector signs in | 16, 18 |

## Never established, on purpose
Who used the supplier account. Whether the voice was synthetic. What happened in the trace gap. How many patient records were read. How svc-backup's secret was obtained.

Datasets are extracts. A row that appears in one lab and not in another is not a contradiction.
