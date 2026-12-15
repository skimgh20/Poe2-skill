@echo off
chcp 65001 >nul
setlocal

echo ============================================
echo  PoE2 듀얼리스트 도우미 - Windows EXE 빌드
echo ============================================

python --version || goto :error
python -c "import tkinter" || goto :tk_error

echo.
echo [1/3] 테스트 실행
python -m unittest discover -s tests -v || goto :error

echo.
echo [2/3] PyInstaller 설치/업데이트
python -m pip install --upgrade pip pyinstaller || goto :error

echo.
echo [3/3] EXE 빌드
python -m PyInstaller --noconfirm --clean --onefile --windowed --noconsole --name PoE2-Duelist-Helper --add-data "poe2_helper\tree_data.json;poe2_helper" main.py || goto :error

echo.
echo 완료: dist\PoE2-Duelist-Helper.exe
pause
exit /b 0

:tk_error
echo.
echo [오류] tkinter 가 없습니다. 파이썬 설치 시 "tcl/tk and IDLE" 를 포함해 다시 설치하세요.
pause
exit /b 1

:error
echo.
echo [오류] 빌드에 실패했습니다. 위 로그를 확인하세요.
pause
exit /b 1
