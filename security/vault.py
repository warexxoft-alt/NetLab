"""Sealed-package helpers (thin re-export of the standalone vault_core module)."""
from vault_core import VaultError, is_machine_bound, machine_fingerprint, seal, unseal  # noqa: F401
