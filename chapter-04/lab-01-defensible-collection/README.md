# Lab 4.1: 500 endpoints in 24 hours (synthetic data)
Tier T0, Python 3.11+. Follow Steps 1 to 6 in Chapter 4. Run commands from this folder.

    python ../../shared/dfirlab/manifest.py create starter/exhibits manifest.json
    python ../../shared/dfirlab/manifest.py verify starter/exhibits manifest.json
    python starter/reconcile.py

evidence.lock.json records the SHA-256 of each shipped exhibit.
Rebuild DS-04 from the repository root: python shared/generators/make_ds04.py
