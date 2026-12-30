"""Cuadros de Windows para abrir y guardar archivos."""

import ctypes
from ctypes import wintypes

SOBRESCRIBIR, EXISTE, CONSERVAR_CARPETA = 0x2, 0x1000, 0x8


class _Peticion(ctypes.Structure):
    _fields_ = [
        ("lStructSize", wintypes.DWORD),
        ("hwndOwner", wintypes.HWND),
        ("hInstance", wintypes.HINSTANCE),
        ("lpstrFilter", wintypes.LPCWSTR),
        ("lpstrCustomFilter", wintypes.LPWSTR),
        ("nMaxCustFilter", wintypes.DWORD),
        ("nFilterIndex", wintypes.DWORD),
        ("lpstrFile", wintypes.LPWSTR),
        ("nMaxFile", wintypes.DWORD),
        ("lpstrFileTitle", wintypes.LPWSTR),
        ("nMaxFileTitle", wintypes.DWORD),
        ("lpstrInitialDir", wintypes.LPCWSTR),
        ("lpstrTitle", wintypes.LPCWSTR),
        ("Flags", wintypes.DWORD),
        ("nFileOffset", wintypes.WORD),
        ("nFileExtension", wintypes.WORD),
        ("lpstrDefExt", wintypes.LPCWSTR),
        ("lCustData", wintypes.LPARAM),
        ("lpfnHook", ctypes.c_void_p),
        ("lpTemplateName", wintypes.LPCWSTR),
        ("pvReserved", ctypes.c_void_p),
        ("dwReserved", wintypes.DWORD),
        ("FlagsEx", wintypes.DWORD),
    ]


def elegir(guardar, propuesto, patron):
    """Ruta elegida, o `None` si se cancela."""
    ruta = ctypes.create_unicode_buffer(propuesto, 1024)
    peticion = _Peticion(
        hwndOwner=ctypes.windll.user32.GetActiveWindow(),
        lpstrFilter=f"{patron}\0{patron}\0\0",
        lpstrFile=ctypes.cast(ruta, wintypes.LPWSTR),
        nMaxFile=1024,
        lpstrDefExt=patron.removeprefix("*."),
        Flags=CONSERVAR_CARPETA | (SOBRESCRIBIR if guardar else EXISTE),
    )
    peticion.lStructSize = ctypes.sizeof(peticion)
    dialogo = ctypes.windll.comdlg32
    aceptado = (dialogo.GetSaveFileNameW if guardar else dialogo.GetOpenFileNameW)(
        ctypes.byref(peticion)
    )
    return ruta.value if aceptado else None
