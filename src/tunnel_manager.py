import subprocess
import threading
import time
import re
import os
import signal
import sys

class TunnelManager:
    def __init__(self):
        self.process = None
        self.public_url = None
        self.is_running = False
        self._thread = None

    def start_tunnel(self, port=8550, on_url_ready=None):
        if self.is_running:
            return

        self.is_running = True

        # Determine the correct SSH command based on OS
        # Using pinggy.io as it worked in tests
        # -o StrictHostKeyChecking=no avoids interaction for new hosts
        # -p 443 is used by pinggy for SSH over 443 to bypass some firewalls
        cmd = [
            "ssh",
            "-p", "443",
            "-R0:localhost:{}".format(port),
            "a.pinggy.io",
            "-o", "StrictHostKeyChecking=no",
            "-o", "UserKnownHostsFile=/dev/null"
        ]

        # Windows specific: create_new_process_group to allow clean killing later
        creationflags = 0
        if sys.platform == "win32":
            creationflags = subprocess.CREATE_NO_WINDOW

        def run_process():
            try:
                self.process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    bufsize=1, # Line buffered
                    creationflags=creationflags
                )

                # Read output to find URL
                while self.is_running and self.process.poll() is None:
                    line = self.process.stdout.readline()
                    if not line:
                        break

                    print(f"[TUNNEL LOG] {line.strip()}") # Debug log

                    # Pinggy outputs: "https://ran-dom-string.a.free.pinggy.link"
                    # Check for http/https URLs in the line
                    if "http" in line:
                        # Clean ANSI color codes if present
                        clean_line = re.sub(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])', '', line)

                        # Extract URL (prefer https)
                        match = re.search(r'(https?://[a-zA-Z0-9.-]+\.pinggy\.link)', clean_line)
                        if match:
                            found_url = match.group(1)
                            # Prefer HTTPS if multiple matches, but take what we get
                            if not self.public_url or "https" in found_url:
                                self.public_url = found_url
                                print(f"[TUNNEL] URL found: {self.public_url}")
                                if on_url_ready:
                                    on_url_ready(self.public_url)
            except Exception as e:
                print(f"[TUNNEL ERROR] {e}")
            finally:
                self.is_running = False
                self.public_url = None

        self._thread = threading.Thread(target=run_process, daemon=True)
        self._thread.start()

    def stop_tunnel(self):
        self.is_running = False
        if self.process:
            try:
                # Terminate the process
                self.process.terminate()
                # Windows might need a stronger kill if terminate doesn't work for ssh
                if sys.platform == "win32":
                    subprocess.call(['taskkill', '/F', '/T', '/PID', str(self.process.pid)])
            except:
                pass
            self.process = None
        self.public_url = None
