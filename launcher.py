#!/usr/bin/env python3
"""Start the SEALED CPE 451 + NetLab package.

    python launcher.py [cpe451_netlab.sealed]        (passphrase from CPE451_VAULT_PASSPHRASE or an interactive prompt)

The package is decrypted into a private runtime folder (RAM-backed /dev/shm where available, else a 0700 temp folder), started with
Streamlit, and the folder is deleted when the app stops. Accounts and progress live OUTSIDE the sealed content in ./data/.
Options: --no-run (decrypt + report only), --extract-to DIR (decrypt to DIR and keep it, for administrators), --port N."""
import argparse
import atexit
import getpass
import os
import shutil
import signal
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import vault_core as V  # noqa: E402


def _runtime_dir():
    for base in ("/dev/shm", None):
        if base and not os.path.isdir(base):
            continue
        try:
            d = tempfile.mkdtemp(prefix="cpe451_", dir=base)
            os.chmod(d, 0o700)
            return d
        except OSError:
            continue
    raise SystemExit("Cannot create a private runtime folder.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sealed", nargs="?", default=os.path.join(HERE, "cpe451_netlab.sealed"))
    ap.add_argument("--no-run", action="store_true")
    ap.add_argument("--extract-to")
    ap.add_argument("--port", default="8501")
    a = ap.parse_args()
    if not os.path.exists(a.sealed):
        raise SystemExit(f"Sealed package not found: {a.sealed}")
    pw = os.environ.get("CPE451_VAULT_PASSPHRASE") or getpass.getpass("Package passphrase: ")
    keep = bool(a.extract_to) or a.no_run
    dest = a.extract_to or _runtime_dir()
    try:
        n = V.unseal(a.sealed, pw, dest)
    except V.VaultError as e:
        shutil.rmtree(dest, ignore_errors=True)
        raise SystemExit(f"Cannot open the package: {e}")
    print(f"Package unsealed ({n} files){' - machine-bound' if V.is_machine_bound(a.sealed) else ''}.")
    data_dir = os.path.join(HERE, "data")
    os.makedirs(data_dir, exist_ok=True)
    try:
        os.chmod(data_dir, 0o700)
    except OSError:
        pass
    env = dict(os.environ, CPE451_DATA_DIR=data_dir, CPE451_INTEGRITY=os.environ.get("CPE451_INTEGRITY", "enforce"), CPE451_SEALED="1")
    env.pop("CPE451_VAULT_PASSPHRASE", None)                      # the app (and anything it runs) never sees the passphrase
    if a.no_run:
        print("Decrypted to", dest, "(--no-run).")
        return 0
    if not keep:
        atexit.register(lambda: shutil.rmtree(dest, ignore_errors=True))
        for sig in (signal.SIGINT, signal.SIGTERM):
            signal.signal(sig, lambda *_: sys.exit(0))
    return subprocess.call([sys.executable, "-m", "streamlit", "run", os.path.join(dest, "app.py"), "--server.headless", "true", "--server.port", str(a.port)], cwd=dest, env=env)


if __name__ == "__main__":
    sys.exit(main())
