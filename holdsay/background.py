"""Windows: the hidden process, the one-copy mutex and the error box."""

import ctypes
import subprocess
import sys
from ctypes import wintypes
from pathlib import Path

MUTEX_NAME = "Local\\holdsay"
SYNCHRONIZE = 0x00100000
ERROR_ALREADY_EXISTS = 183
MB_ICONERROR = 0x10


def load_kernel32() -> ctypes.WinDLL:
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.CreateMutexW.argtypes = (ctypes.c_void_p, wintypes.BOOL, wintypes.LPCWSTR)
    kernel32.CreateMutexW.restype = wintypes.HANDLE
    kernel32.OpenMutexW.argtypes = (wintypes.DWORD, wintypes.BOOL, wintypes.LPCWSTR)
    kernel32.OpenMutexW.restype = wintypes.HANDLE
    kernel32.CloseHandle.argtypes = (wintypes.HANDLE,)
    kernel32.CloseHandle.restype = wintypes.BOOL
    return kernel32


def take_mutex() -> bool:
    """False if a copy already runs. Windows frees the mutex when we exit."""
    handle = load_kernel32().CreateMutexW(None, False, MUTEX_NAME)
    return bool(handle) and ctypes.get_last_error() != ERROR_ALREADY_EXISTS


def is_running() -> bool:
    """Look for the mutex without taking it."""
    kernel32 = load_kernel32()
    handle = kernel32.OpenMutexW(SYNCHRONIZE, False, MUTEX_NAME)
    if not handle:
        return False
    kernel32.CloseHandle(handle)
    return True


def start_hidden() -> None:
    python = Path(sys.executable).with_name("pythonw.exe")  # no console window
    subprocess.Popen(
        [str(python), "-m", "holdsay", "--hidden"],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP,
        close_fds=True,
    )


def show_error(message: str) -> None:
    """A message box: the hidden process has no console to print to."""
    ctypes.WinDLL("user32").MessageBoxW(None, message, "holdsay", MB_ICONERROR)
