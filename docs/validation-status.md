# Validation Status

| Status | Meaning |
|---|---|
| LOCALLY VALIDATED | Executed on a local machine with stated versions and synthetic data, and passed |
| EXECUTION VALIDATION REQUIRED | Not yet executed in the stated environment |
| DESIGN VALIDATED | Reviewed against the book and its sources; nothing executed |

| Item | Status | Evidence |
|---|---|---|
| Labs 1.1 to 18.1, core path | LOCALLY VALIDATED | 2027-01-01, Linux container, Python 3.13.18, versions in `requirements.txt`, `python -m pytest` |
| Exhibits rebuild byte for byte | LOCALLY VALIDATED | 2027-01-01, same run |
| Sigma to KQL conversion | LOCALLY VALIDATED | 2027-01-01, versions in `requirements-kql.txt`. The query has not been run in Microsoft Sentinel |
| Windows and macOS | EXECUTION VALIDATION REQUIRED | The workflow covers both but has not run yet |
| GitHub Actions workflows | EXECUTION VALIDATION REQUIRED | Not yet run on a hosted runner |
| Plaso steps in Lab 7.1 | LOCALLY VALIDATED | 2027-01-01, Plaso 20261229 on Linux, output as printed in Chapter 7 |
| Timesketch import in Lab 7.1 | EXECUTION VALIDATION REQUIRED | The CSV has the required columns. It has not been imported |
| capa exercise in Lab 9.1 | EXECUTION VALIDATION REQUIRED | Output in the book comes from an earlier run that is not repeated here |
| Optional labs (2 and above in each chapter) | DESIGN VALIDATED | Described in the book. Nothing is supplied |
| Stated lab hours | DESIGN VALIDATED | Estimates. No outside tester has timed the labs |
