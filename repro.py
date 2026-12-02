"""Time Omarchy's dsh_decompress on DeepSeek Harness-style logs of many small zstd frames."""

import os
import sys
import time
import urllib.request
from compression import zstd

REPO = os.environ.get("OMARCHY_REPO", "omacom/omarchy")
COMMIT = os.environ.get("OMARCHY_COMMIT", "3563cc9e")
URL = f"https://raw.githubusercontent.com/{REPO}/{COMMIT}/shell/plugins/agents/collectors.py"

namespace = {"__name__": "collectors"}
exec(urllib.request.urlopen(URL).read().decode(), namespace)
dsh_decompress = namespace["dsh_decompress"]

print(f"{REPO} {COMMIT}, Python {sys.version.split()[0]}")
for frames in (2000, 4000, 8000):
  # dsh appends one zstd frame per record; random bytes keep each frame about 2 KiB.
  log = b"".join(zstd.compress(os.urandom(2048).hex().encode() + b"\n") for _ in range(frames))
  start = time.perf_counter()
  inflated = dsh_decompress(log)
  seconds = time.perf_counter() - start
  print(f"{frames:5} frames, {len(log) >> 10:5} KiB log: {seconds:6.2f} s ({len(inflated) >> 10} KiB out)")
