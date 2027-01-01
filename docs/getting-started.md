# Getting Started

## 1. Get the files
Clone the repository with GitHub Desktop or git. Avoid the ZIP download if you can: a clone lets you see exactly what changed.

## 2. Create an environment
Windows PowerShell:
```
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```
macOS or Linux:
```
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```
If PowerShell blocks the activation script, skip that line and use `.venv\Scripts\python.exe` in place of `python`.

## 3. Verify before you trust
```
python shared/scripts/check-setup.py
```
This checks your setup and compares every exhibit with its lock file.

## 4. Start a lab
Change into the lab folder and follow its README. Run commands from that folder unless the README says otherwise.

Some labs ask you to copy `starter` to `work` first. In PowerShell the command is `Copy-Item -Recurse starter work`. To start again, delete `work`.

## If something goes wrong
| Problem | Try |
|---|---|
| Exhibits do not match before you begin | Your tools changed the line endings. Clone again without editing |
| `yaml` error on run | Check indentation, and quote text that contains a colon |
| `No module named ...` | The environment is not active. Repeat step 2 |
| A time is rejected | Write the offset, or use UTC and quote it: `"2027-01-31T09:00:00Z"` |
| A checker disagrees with you | Read why. It compares your answer with this dataset. It can be wrong about wording, and an issue report is welcome |
