"""Provision the two demo ESP MQTT identities on an already configured Pi.

Run interactively with sudo on the Pi. This script never prints passwords or
passes them as command-line arguments. It does not modify the repository.
"""

from __future__ import annotations

import os
from pathlib import Path
import pwd
import secrets
import shutil
import stat
import subprocess
import tempfile
from datetime import datetime, timezone


PASSWORD_FILE = Path("/etc/mosquitto/gonogo.passwd")
CREDENTIAL_FILE = Path("/home/csi/gonogo/config/esp-mqtt-credentials.txt")
ESP_USERS = ("esp32s3-457b3c", "esp32s3-4712d0")


def main() -> None:
    if os.geteuid() != 0:
        raise SystemExit("Run this script with sudo on the Pi.")
    if not PASSWORD_FILE.is_file():
        raise SystemExit(f"Missing broker password file: {PASSWORD_FILE}")
    if CREDENTIAL_FILE.exists():
        raise SystemExit(f"Existing credential file; refusing to overwrite: {CREDENTIAL_FILE}")

    current = PASSWORD_FILE.read_bytes()
    users = {line.split(b":", 1)[0].decode("ascii") for line in current.splitlines() if b":" in line}
    if "gonogo-hub" not in users:
        raise SystemExit("gonogo-hub account is missing; refusing to change broker accounts.")
    already_present = set(ESP_USERS) & users
    if already_present:
        raise SystemExit(f"ESP account already exists; refusing to rotate it: {sorted(already_present)}")

    config_dir = CREDENTIAL_FILE.parent
    if not config_dir.is_dir():
        raise SystemExit(f"Missing private config directory: {config_dir}")
    csi = pwd.getpwnam("csi")
    credentials = {user: secrets.token_urlsafe(24) for user in ESP_USERS}

    # This tmpfs file exists only long enough for Mosquitto to hash its lines.
    fd, plain_path = tempfile.mkstemp(prefix="gonogo-esp-mqtt-", dir="/dev/shm")
    try:
        with os.fdopen(fd, "w", encoding="ascii") as plain:
            for user, password in credentials.items():
                plain.write(f"{user}:{password}\n")
        subprocess.run(["mosquitto_passwd", "-U", plain_path], check=True)
        hashed = Path(plain_path).read_bytes()
    finally:
        Path(plain_path).unlink(missing_ok=True)

    if len(hashed.splitlines()) != len(ESP_USERS):
        raise SystemExit("Mosquitto did not produce the expected hashed accounts.")
    old_stat = PASSWORD_FILE.stat()
    backup = PASSWORD_FILE.with_name(
        f"gonogo.passwd.backup-{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}"
    )
    shutil.copy2(PASSWORD_FILE, backup)
    os.chown(backup, old_stat.st_uid, old_stat.st_gid)
    os.chmod(backup, 0o600)

    # Store plaintext outside Git so it can be given to Part 1 privately.
    secret_fd = os.open(CREDENTIAL_FILE, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(secret_fd, "w", encoding="ascii") as secret_file:
        os.fchown(secret_file.fileno(), csi.pw_uid, csi.pw_gid)
        for user, password in credentials.items():
            secret_file.write(f"{user}={password}\n")
        secret_file.flush()
        os.fsync(secret_file.fileno())

    fd, staged_path = tempfile.mkstemp(prefix=".gonogo.passwd-", dir=PASSWORD_FILE.parent)
    try:
        with os.fdopen(fd, "wb") as staged:
            staged.write(current)
            if current and not current.endswith(b"\n"):
                staged.write(b"\n")
            staged.write(hashed)
            staged.flush()
            os.fsync(staged.fileno())
        os.chown(staged_path, old_stat.st_uid, old_stat.st_gid)
        os.chmod(staged_path, stat.S_IMODE(old_stat.st_mode))
        os.replace(staged_path, PASSWORD_FILE)
    finally:
        Path(staged_path).unlink(missing_ok=True)

    subprocess.run(["systemctl", "restart", "mosquitto"], check=True)
    subprocess.run(["systemctl", "is-active", "--quiet", "mosquitto"], check=True)
    print(f"ESP MQTT accounts added; broker active. Private credentials: {CREDENTIAL_FILE}")
    print(f"Previous password file backup: {backup}")
    print("Share the two passwords privately. Never post them to Git or a PR.")


if __name__ == "__main__":
    main()
