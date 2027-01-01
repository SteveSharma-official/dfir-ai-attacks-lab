"""Show the headers that matter in one saved message. Usage: python read_headers.py message.eml"""
import email, hashlib, pathlib, sys
from email import policy

raw = pathlib.Path(sys.argv[1]).read_bytes()
m = email.message_from_bytes(raw, policy=policy.default)
print("SHA-256", hashlib.sha256(raw).hexdigest())
for name in ("Date", "From", "Message-ID", "Authentication-Results"):
    print(f"{name}: {m.get(name, 'MISSING')}")
hops = list(reversed(m.get_all("Received", [])))
print(f"Received hops: {len(hops)} (oldest first)")
for h in hops:
    print("  " + " ".join(h.split()))
if not hops:
    print("WARNING: no Received headers. This is not the original message.")
