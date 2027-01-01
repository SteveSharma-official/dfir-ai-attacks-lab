# Lab 12.1. The engineer on the plane

Tier T0, about 3 hours, dataset DS-12. Python 3.11 or later. All data is synthetic.

**About the recording.** `01_call_native.wav` holds tones, not a voice. Each tone marks one turn of speech.
Nobody was recorded and no voice was cloned. You practise custody, format checks and testing a transcript against the sound.

    python -m pip install -r requirements.txt
    cp -r starter work && cd work       # PowerShell: Copy-Item -Recurse starter work; cd work
    python run.py verify
    python sound.py                     # which machine segments have sound under them?
    python run.py check                 # fails until you complete finding.yaml
    python ../lab-changes/break.py      # break it safely
    python run.py check
    python run.py seal

ExifTool, ffprobe, c2patool and Wireshark are optional. Chapter 12 shows the commands.
Never clone a colleague's voice, even for an exercise. Worked answers are in `solution/`. Try first.
