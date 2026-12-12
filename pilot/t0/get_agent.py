# T0: downloads Microsoft's Azure Pipelines agent v5.282.0 (win-x64), checks its SHA-256 against the release's published hash,
# and unpacks it into pilot\agent\a1. Approved by Mohammad on 2026-12-09 (open point O2). Stops on any mismatch.
import hashlib, os, sys, urllib.request, zipfile

VER = "5.282.0"
URL = f"https://download.agent.dev.azure.com/agent/{VER}/vsts-agent-win-x64-{VER}.zip"
SHA256 = "19498d45074764c54ad3dc1e431ae9b80787a39f402361d48842d3b7e68379be"   # from the v5.282.0 release notes
ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "agent")
PKG = os.path.join(ROOT, "pkg", f"vsts-agent-win-x64-{VER}.zip")
DEST = os.path.join(ROOT, "a1")

os.makedirs(os.path.dirname(PKG), exist_ok=True)
if not os.path.exists(PKG):
    with urllib.request.urlopen(URL, timeout=600) as r, open(PKG + ".part", "wb") as f:
        while True:
            chunk = r.read(1 << 20)
            if not chunk: break
            f.write(chunk)
    os.replace(PKG + ".part", PKG)
h = hashlib.sha256(open(PKG, "rb").read()).hexdigest()
print("package", os.path.basename(PKG), os.path.getsize(PKG), "bytes; sha256", "matches" if h == SHA256 else "DIFFERS")
if h != SHA256:
    os.remove(PKG); sys.exit("hash mismatch: the package was deleted and nothing was unpacked")
if os.path.exists(os.path.join(DEST, "config.cmd")):
    print("already unpacked in", DEST)
else:
    os.makedirs(DEST, exist_ok=True)
    with zipfile.ZipFile(PKG) as z: z.extractall(DEST)
    print("unpacked", sum(len(f) for _, _, f in os.walk(DEST)), "files into", DEST)
print("config.cmd present:", os.path.exists(os.path.join(DEST, "config.cmd")))
