"""Ventana sin el marco de Windows. La cabecera de la aplicación hace de barra de título y Windows sigue moviendo,
acoplando y cambiando de tamaño la ventana."""

import ctypes
import sys
from ctypes import wintypes

import carb.windowing
import omni.appwindow

BORDE_PX = 6
WM_CLOSE, WM_NCCALCSIZE, WM_NCHITTEST, WM_SYSCOMMAND = 0x10, 0x83, 0x84, 0x112
GWLP_WNDPROC = -4
DWMWA_USE_IMMERSIVE_DARK_MODE = 20
SC_MINIMIZE, SC_MAXIMIZE, SC_RESTORE = 0xF020, 0xF030, 0xF120
SM_CXSIZEFRAME, SM_CYSIZEFRAME, SM_CXPADDEDBORDER = 32, 33, 92
# SWP_FRAMECHANGED sin mover, cambiar de tamaño, de orden ni activar. No espera: Kit atiende la ventana en otro hilo.
SWP_MARCO = 0x4037
HTCLIENT, HTCAPTION = 1, 2
# Zona del borde según la fila (arriba, dentro, abajo) y la columna (izquierda, dentro, derecha).
BORDES = ((13, 12, 14), (10, HTCLIENT, 11), (16, 15, 17))

LRESULT = ctypes.c_ssize_t
PROCESO = ctypes.WINFUNCTYPE(
    LRESULT, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM
)
u32 = ctypes.WinDLL("user32")
u32.SetWindowLongPtrW.argtypes = (wintypes.HWND, ctypes.c_int, ctypes.c_void_p)
u32.SetWindowLongPtrW.restype = ctypes.c_void_p
u32.CallWindowProcW.argtypes = (ctypes.c_void_p, *PROCESO._argtypes_)
u32.CallWindowProcW.restype = LRESULT
u32.PostMessageW.argtypes = PROCESO._argtypes_
u32.SetWindowPos.argtypes = (wintypes.HWND, wintypes.HWND, *[ctypes.c_int] * 4, wintypes.UINT)
for _nombre in ("IsWindow", "IsZoomed", "GetDpiForWindow"):
    getattr(u32, _nombre).argtypes = (wintypes.HWND,)
u32.GetWindowRect.argtypes = u32.ScreenToClient.argtypes = (wintypes.HWND, ctypes.c_void_p)


def _ventana():
    if "--no-window" in sys.argv:  # al medir o grabar
        return None
    nativa = carb.windowing.acquire_windowing_interface().get_native_window(
        omni.appwindow.get_default_app_window().get_window()
    )
    leer = ctypes.pythonapi.PyCapsule_GetPointer
    leer.argtypes, leer.restype = (ctypes.py_object, ctypes.c_char_p), ctypes.c_void_p
    nombre = ctypes.pythonapi.PyCapsule_GetName
    nombre.argtypes, nombre.restype = (ctypes.py_object,), ctypes.c_char_p
    return leer(nativa, nombre(nativa))


def oscurecer():
    """Pone oscura la barra de Windows, que se ve mientras carga la escena."""
    hwnd, si = _ventana(), ctypes.c_int(1)
    if hwnd:
        ctypes.WinDLL("dwmapi").DwmSetWindowAttribute(
            wintypes.HWND(hwnd), DWMWA_USE_IMMERSIVE_DARK_MODE, ctypes.byref(si), ctypes.sizeof(si)
        )


class Marco:
    def __init__(self, arrastra):
        """`arrastra` dice si un punto de la ventana, en píxeles, mueve la ventana."""
        self.arrastra = arrastra
        self.hwnd = _ventana()
        self.previo = None
        if not u32.IsWindow(self.hwnd):
            return
        self.proceso = PROCESO(self._mensaje)
        self.previo = u32.SetWindowLongPtrW(
            self.hwnd, GWLP_WNDPROC, ctypes.cast(self.proceso, ctypes.c_void_p)
        )
        self._recalcular()

    def _recalcular(self):
        u32.SetWindowPos(self.hwnd, None, 0, 0, 0, 0, SWP_MARCO)

    def _mensaje(self, hwnd, mensaje, w, l):
        if mensaje == WM_NCCALCSIZE and w:
            # Maximizada, Windows la saca de la pantalla lo que mide su marco.
            if self.maximizada:
                caja = ctypes.cast(l, ctypes.POINTER(wintypes.RECT)).contents
                ppp = u32.GetDpiForWindow(hwnd)
                x, y, relleno = (
                    u32.GetSystemMetricsForDpi(k, ppp)
                    for k in (SM_CXSIZEFRAME, SM_CYSIZEFRAME, SM_CXPADDEDBORDER)
                )
                caja.left += x + relleno
                caja.right -= x + relleno
                caja.top += y + relleno
                caja.bottom -= y + relleno
            return 0
        if mensaje == WM_NCHITTEST:
            return self._zona(
                ctypes.c_short(l & 0xFFFF).value, ctypes.c_short(l >> 16 & 0xFFFF).value
            )
        return u32.CallWindowProcW(self.previo, hwnd, mensaje, w, l)

    def _zona(self, x, y):
        if not self.maximizada:
            caja = wintypes.RECT()
            u32.GetWindowRect(self.hwnd, ctypes.byref(caja))
            fila = 0 if y < caja.top + BORDE_PX else 2 if y >= caja.bottom - BORDE_PX else 1
            columna = 0 if x < caja.left + BORDE_PX else 2 if x >= caja.right - BORDE_PX else 1
            if (fila, columna) != (1, 1):
                return BORDES[fila][columna]
        punto = wintypes.POINT(x, y)
        u32.ScreenToClient(self.hwnd, ctypes.byref(punto))
        return HTCAPTION if self.arrastra((punto.x, punto.y)) else HTCLIENT

    @property
    def maximizada(self):
        return bool(u32.IsZoomed(self.hwnd))

    def _ordenar(self, orden):
        u32.PostMessageW(self.hwnd, WM_SYSCOMMAND, orden, 0)

    def minimizar(self):
        self._ordenar(SC_MINIMIZE)

    def alternar(self):
        self._ordenar(SC_RESTORE if self.maximizada else SC_MAXIMIZE)

    def cerrar(self):
        u32.PostMessageW(self.hwnd, WM_CLOSE, 0, 0)

    def soltar(self):
        if self.previo:
            u32.SetWindowLongPtrW(self.hwnd, GWLP_WNDPROC, self.previo)
            self.previo = None
            self._recalcular()
