# -*- coding: utf-8 -*-
"""PoE2 빌드 도우미 (듀얼리스트 · 위치 · 소서리스) — 실행 진입점.

사용법::

    python main.py

PyInstaller 빌드::

    pyinstaller --onefile --windowed --name PoE2-Duelist-Helper main.py
"""

import os
import sys


def _enable_windows_dpi() -> None:
    """윈도우 고해상도에서 글자가 번지지 않게 DPI 인식을 켠다."""
    if os.name != "nt":
        return
    try:
        import ctypes
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass


def main() -> int:
    _enable_windows_dpi()
    try:
        from poe2_helper.ui import run
    except ImportError as exc:  # tkinter 미설치 환경
        sys.stderr.write(
            "tkinter 를 불러오지 못했습니다.\n"
            f"  원인: {exc}\n"
            "  Windows: 파이썬 설치 시 'tcl/tk and IDLE' 를 포함해 설치하세요.\n"
            "  Ubuntu/Debian: sudo apt install python3-tk\n"
        )
        return 1
    run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
