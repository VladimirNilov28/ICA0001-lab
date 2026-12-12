"""Stand-in for `ssh` in unit tests: runs the remote command locally with `sh -c`.

The runner calls:  ssh -T -o BatchMode=yes -o ConnectTimeout=10 DEST "sh -c '...'"
so the "remote command" is the last argument. stdin is passed through unchanged.
If FAKE_SSH_LOG is set, the full argv is appended to that file as one JSON line.
"""

import json
import os
import subprocess
import sys

log = os.environ.get("FAKE_SSH_LOG")
if log:
    with open(log, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(sys.argv[1:]) + "\n")

sys.exit(subprocess.run(["sh", "-c", sys.argv[-1]]).returncode)
