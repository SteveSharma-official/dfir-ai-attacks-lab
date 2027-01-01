# Changelog

## 0.2.1 (1 January 2027)
- The fictional company is now Victorian Cross Health Group, short form VCHG. Exhibits and lock files are rebuilt, so every hash that covers the name has changed.
- Lab 9.1: `make_samples.py` wrote samples that would not run. Fixed, and the rebuild test now covers the samples.

## 0.2.0 (1 January 2027)
- All 18 core labs. New: 1.1, 2.1, 3.1, 6.1, 10.1 and 12.1. Merged from chapter packs: 4.1, 5.1, 7.1 to 9.1, 11.1, 13.1 to 18.1.
- One set of case facts (`docs/case-facts.md`). Accounts, addresses and times that differed between packs now agree, and a test guards them.
- Labs run from their own folders, as the book describes. `start-lab.py` and the `workspace/` folder are gone. Labs 4.1 and 13.1 from 0.1.0 are replaced by the versions printed in the book.
- One `requirements.txt` for everything, and one test suite that runs every lab: start, answer, break, repair.

## 0.1.0 (31 December 2026)
- Repository structure, checker, evidence generators and tests.
- Lab 4.1, 500 Endpoints in 24 Hours.
- Lab 13.1, Prove What the Agent Did.
- Templates for custody, exhibits, findings, AI use and provider requests.
- One Sigma rule with its KQL conversion and tests, ready for Lab 8.1.
