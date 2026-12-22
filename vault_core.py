"""Sealed-package cryptography - standalone (used by launcher.py, tools/seal_package.py and security/vault.py).

A sealed package is ONE file: MAGIC | flags | 16-byte salt | Fernet token (AES-128-CBC + HMAC-SHA256, authenticated).
The key is scrypt(passphrase [+ machine fingerprint]). A copied, cloned or imaged sealed file is useless without the passphrase;
with --bind-machine it is also useless on any other machine. Any modification of the file is detected on unsealing."""
import base64
import hashlib
import io
import os
import platform
import subprocess
import sys
import uuid
import zipfile

from cryptography.fernet import Fernet, InvalidToken

MAGIC = b"CPE451SEAL1"
SKIP_DIRS = {"__pycache__", ".git", ".venv", "venv", ".pytest_cache"}
SKIP_EXT = (".pyc", ".db", ".db-journal", ".sealed", ".zip")


class VaultError(Exception):
    """Wrong passphrase / wrong machine / tampered or malformed sealed package."""


def _stable_machine_id() -> str:
    """A hardware/OS identifier that is the same on every run of this computer ('' when none is available).
    Linux /etc/machine-id, Windows MachineGuid, macOS IOPlatformUUID, else a real (non-random) MAC address.
    NOTE: uuid.getnode() alone is NOT used - without a network adapter Python returns a different random value per process."""
    for path in ("/etc/machine-id", "/var/lib/dbus/machine-id"):
        try:
            v = open(path, encoding="ascii").read().strip()
            if v:
                return "linux:" + v
        except OSError:
            pass
    if sys.platform.startswith("win"):
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Cryptography", 0, winreg.KEY_READ | getattr(winreg, "KEY_WOW64_64KEY", 0)) as k:
                return "win:" + str(winreg.QueryValueEx(k, "MachineGuid")[0])
        except Exception:
            pass
    if sys.platform == "darwin":
        try:
            out = subprocess.run(["ioreg", "-rd1", "-c", "IOPlatformExpertDevice"], capture_output=True, text=True, timeout=5).stdout
            for line in out.splitlines():
                if "IOPlatformUUID" in line:
                    return "mac:" + line.split("=")[-1].strip().strip('"')
        except Exception:
            pass
    node = uuid.getnode()
    return "" if (node >> 40) & 1 else "mac-addr:" + hex(node)      # multicast bit set = random, not a real address


def machine_fingerprint() -> str:
    mid = _stable_machine_id()
    if not mid:
        raise VaultError("this computer has no stable hardware/OS identifier - machine binding is not possible here")
    return hashlib.sha256("|".join([mid, platform.system(), platform.machine()]).encode()).hexdigest()


def _key(passphrase: str, salt: bytes, bind: bool) -> bytes:
    if not passphrase:
        raise VaultError("empty passphrase")
    material = passphrase.encode("utf-8") + ((b"|" + machine_fingerprint().encode()) if bind else b"")
    return base64.urlsafe_b64encode(hashlib.scrypt(material, salt=salt, n=2 ** 15, r=8, p=1, dklen=32, maxmem=2 ** 27))


def seal(src_dir: str, out_path: str, passphrase: str, bind_machine: bool = False) -> int:
    """Zip src_dir (without caches, databases, zips, sealed files) and encrypt it. Returns the number of files sealed."""
    if bind_machine:
        machine_fingerprint()                                 # fail early if this computer cannot be bound
    buf, n = io.BytesIO(), 0
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for d, dirs, files in os.walk(src_dir):
            dirs[:] = sorted(x for x in dirs if x not in SKIP_DIRS)
            for f in sorted(files):
                if f.endswith(SKIP_EXT):
                    continue
                full = os.path.join(d, f)
                z.write(full, os.path.relpath(full, src_dir).replace(os.sep, "/"))
                n += 1
    salt = os.urandom(16)
    token = Fernet(_key(passphrase, salt, bind_machine)).encrypt(buf.getvalue())
    with open(out_path, "wb") as fh:
        fh.write(MAGIC + bytes([1 if bind_machine else 0]) + salt + token)
    return n


def unseal(sealed_path: str, passphrase: str, dest_dir: str) -> int:
    """Decrypt and extract into dest_dir. Raises VaultError on any failure. Returns the number of files extracted."""
    blob = open(sealed_path, "rb").read()
    if not blob.startswith(MAGIC) or len(blob) < len(MAGIC) + 18:
        raise VaultError("not a sealed package")
    bind = blob[len(MAGIC)] == 1
    salt = blob[len(MAGIC) + 1:len(MAGIC) + 17]
    try:
        data = Fernet(_key(passphrase, salt, bind)).decrypt(blob[len(MAGIC) + 17:])
    except InvalidToken:
        raise VaultError("wrong passphrase, wrong machine (machine-bound package) or the file was modified") from None
    dest, n = os.path.abspath(dest_dir), 0
    os.makedirs(dest, exist_ok=True)
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for info in z.infolist():
            target = os.path.abspath(os.path.join(dest, info.filename))
            if not (target == dest or target.startswith(dest + os.sep)):
                raise VaultError("unsafe path inside the package")
            if info.is_dir():
                os.makedirs(target, exist_ok=True)
                continue
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with open(target, "wb") as fh:
                fh.write(z.read(info))
            n += 1
    return n


def is_machine_bound(sealed_path: str) -> bool:
    with open(sealed_path, "rb") as fh:
        head = fh.read(len(MAGIC) + 1)
    return head.startswith(MAGIC) and head[len(MAGIC)] == 1
