"""Administrator tool for protecting the package.

  python tools/seal_package.py manifest                         write MANIFEST.json (integrity hashes) - run after every legitimate edit
  python tools/seal_package.py verify                           check the package against MANIFEST.json
  python tools/seal_package.py seal OUT_DIR [--bind-machine]    build the distributable: OUT_DIR/{cpe451_netlab.sealed, launcher.py, vault_core.py, requirements.txt, README_SEALED.txt}
  python tools/seal_package.py unseal SEALED_FILE DEST          decrypt (administrator recovery)
Passphrase: environment variable CPE451_VAULT_PASSPHRASE, otherwise an interactive prompt (never a command-line argument)."""
import getpass
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import vault_core as V                      # noqa: E402
from security import integrity              # noqa: E402

README = """CPE 451 + NetLab - SEALED package
=================================
cpe451_netlab.sealed  is the whole application, encrypted (AES + HMAC, scrypt key). It cannot be read, copied usefully, cloned or imaged
without the passphrase{bind}.
Start:   pip install -r requirements.txt   then   python launcher.py
The launcher asks for the passphrase (or reads CPE451_VAULT_PASSPHRASE), decrypts into a private runtime folder, starts the app and
deletes the folder when the app stops. Accounts and progress are stored in ./data/ (protect this folder with OS permissions / disk encryption).
Only administrators can download or export anything from the running app.
"""


def _pass(confirm=False):
    pw = os.environ.get("CPE451_VAULT_PASSPHRASE") or getpass.getpass("Passphrase: ")
    if confirm and not os.environ.get("CPE451_VAULT_PASSPHRASE") and getpass.getpass("Repeat passphrase: ") != pw:
        raise SystemExit("Passphrases differ.")
    if len(pw) < 12:
        raise SystemExit("Use a passphrase of at least 12 characters.")
    return pw


def main(argv):
    if not argv:
        print(__doc__); return 1
    cmd = argv[0]
    if cmd == "manifest":
        print("MANIFEST.json written:", integrity.write(ROOT), "files"); return 0
    if cmd == "verify":
        r = integrity.verify(ROOT); print(r); return 0 if r["ok"] else 1
    if cmd == "seal":
        out = argv[1]; bind = "--bind-machine" in argv; os.makedirs(out, exist_ok=True)
        integrity.write(ROOT)
        n = V.seal(ROOT, os.path.join(out, "cpe451_netlab.sealed"), _pass(confirm=True), bind_machine=bind)
        for f in ("launcher.py", "vault_core.py", "requirements.txt"):
            shutil.copy(os.path.join(ROOT, f), os.path.join(out, f))
        with open(os.path.join(out, "requirements.txt"), "a") as fh:
            fh.write("cryptography>=42\n")
        open(os.path.join(out, "README_SEALED.txt"), "w").write(README.format(bind=" (and, being machine-bound, not on any other computer)" if bind else ""))
        print(f"sealed {n} files into {out}" + (" (machine-bound)" if bind else "")); return 0
    if cmd == "unseal":
        print("extracted", V.unseal(argv[1], _pass(), argv[2]), "files"); return 0
    print(__doc__); return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
