# Lab 8.1. Credential-compromise map

Tier T1. About 3.5 hours. Dataset DS-08 (synthetic JSON Lines, not EVTX). No network or account
needed after installing the packages.

## Set up
    python -m pip install -r requirements.txt
    cp -r starter work && cd work          # PowerShell: Copy-Item -Recurse starter work; cd work
    python run.py verify

## Task
1. Read `exhibits/collection-notes.txt`.
2. `python run.py hunt`, then `python run.py query tickets|logons|replication|accounts`.
3. Tune `dcsync_tuned.yml` and complete `map.yaml`.
4. `python run.py check` until it says PASS.

## Break it safely
    python ../lab-changes/break.py
    python run.py check --exhibits broken
Fix the rule and the map, then run `python run.py seal` against the original exhibits.

## Hand in
map.yaml, dcsync_tuned.yml, seal.json

## Limits
The checker was written for this dataset. A PASS says nothing about a real network.
A worked answer is in `../solution/` (use `dcsync_tuned_after_break.yml` for the break step
and set `sync_account_source_ip: 10.20.10.15`).

## Rebuild the dataset
    python ../../../shared/generators/ds08.py     # from the work folder
