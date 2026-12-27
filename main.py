"""Sandbox entrypoint: hand the bind-by-receipt file to the grader.

The live bot (bot.py) runs on our own infrastructure against
predicted.gg's paper perpetuals. This offline program only copies
PREDICTED.json from the repository root into /output.
"""
import os
import shutil
import sys

repo = os.environ.get("MAKEFUN_BOT_DIR", "/bot")
out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
src = os.path.join(repo, "PREDICTED.json")
if not os.path.exists(src):
    print(f"bind file missing: {src}", file=sys.stderr)
    sys.exit(1)
os.makedirs(out, exist_ok=True)
shutil.copyfile(src, os.path.join(out, "PREDICTED.json"))
print("PREDICTED.json copied to output")
