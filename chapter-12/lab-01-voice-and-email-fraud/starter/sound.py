"""Where is there sound? Compares the recording with the machine transcript. Standard library only.
Usage: python sound.py"""
import array, json, pathlib, sys, wave

ex = pathlib.Path(__file__).resolve().parent / "exhibits"
with wave.open(str(ex / "01_call_native.wav")) as w:
    rate, n = w.getframerate(), w.getnframes()
    print(f"01_call_native.wav: {n / rate:.1f} s, {w.getnchannels()} channel, {rate} Hz, {w.getsampwidth() * 8}-bit PCM")
    s = array.array("h", w.readframes(n))
if sys.byteorder == "big":
    s.byteswap()
print("\nTRANSCRIPT SEGMENTS AND THE SHARE OF EACH THAT HOLDS SOUND")
for seg in json.loads((ex / "09_machine_transcript.json").read_text(encoding="utf-8"))["segments"]:
    part = s[int(seg["start"] * rate):int(seg["end"] * rate)]
    share = sum(abs(x) > 500 for x in part) / len(part)
    print(f"{seg['start']:5.1f} to {seg['end']:4.1f}  {share:5.0%}  {seg['text']}")
