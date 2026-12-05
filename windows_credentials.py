"""Read the single user-provisioned credential; never save or enumerate secrets."""

import ctypes
import sys
from ctypes import wintypes

TARGET = "TranscriptionStudio/OpenAI/APIKey"


class _Credential(ctypes.Structure):
    _fields_ = [
        ("Flags", wintypes.DWORD), ("Type", wintypes.DWORD),
        ("TargetName", wintypes.LPWSTR), ("Comment", wintypes.LPWSTR),
        ("LastWritten", wintypes.FILETIME), ("CredentialBlobSize", wintypes.DWORD),
        ("CredentialBlob", ctypes.POINTER(ctypes.c_ubyte)),
        ("Persist", wintypes.DWORD), ("AttributeCount", wintypes.DWORD),
        ("Attributes", ctypes.c_void_p), ("TargetAlias", wintypes.LPWSTR),
        ("UserName", wintypes.LPWSTR),
    ]


def read_openai_key() -> str | None:
    """Return an optional key from this Windows user's exact generic credential."""
    if sys.platform != "win32":
        return None
    try:
        api = ctypes.WinDLL("Advapi32.dll", use_last_error=True)
        pointer = ctypes.POINTER(_Credential)()
        api.CredReadW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD,
                                 wintypes.DWORD, ctypes.POINTER(type(pointer))]
        api.CredReadW.restype = wintypes.BOOL
        api.CredFree.argtypes = [ctypes.c_void_p]
        api.CredFree.restype = None
        if not api.CredReadW(TARGET, 1, 0, ctypes.byref(pointer)):
            return None
        try:
            credential = pointer.contents
            size = credential.CredentialBlobSize
            if not credential.CredentialBlob or not 0 < size <= 2560 or size % 2:
                return None
            key = ctypes.string_at(credential.CredentialBlob, size).decode("utf-16-le").strip()
            # Do not assume a particular vendor key prefix or length.
            return key if key and all(33 <= ord(c) <= 126 for c in key) else None
        finally:
            api.CredFree(pointer)
    except (OSError, ValueError, UnicodeError):
        # Never include credential data or OS exception text in diagnostics.
        return None
