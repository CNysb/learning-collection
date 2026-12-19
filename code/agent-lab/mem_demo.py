import os
import signal
import subprocess

p = subprocess.Popen(
    ["sh", "-c", "sleep 300 & sleep 300 & wait"], start_new_session=True
)

os.killpg(os.getpgid(p.pid), signal.SIGTERM)
