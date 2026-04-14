@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion
cd /d "%~dp0"

echo === Кейс 4: сборка Windows exe (PyInstaller + pygame-ce) ===
echo Корень проекта: %CD%
echo.

where python >nul 2>nul
if errorlevel 1 (
    echo [ОШИБКА] Python не найден в PATH. Установите Python 3.10+ с python.org ^(галочка Add to PATH^).
    pause
    exit /b 1
)

if not exist "main.py" (
    echo [ОШИБКА] Запускайте батник из корня репозитория ^(рядом с main.py^).
    pause
    exit /b 1
)

echo Создание виртуального окружения .venv ...
if not exist ".venv\Scripts\python.exe" (
    python -m venv .venv
    if errorlevel 1 (
        echo [ОШИБКА] Не удалось создать venv.
        pause
        exit /b 1
    )
)

call ".venv\Scripts\activate.bat"
python -m pip install --upgrade pip
echo.
echo Установка зависимостей ...
pip install -r requirements.txt
if errorlevel 1 (
    echo [ОШИБКА] pip install requirements.txt
    pause
    exit /b 1
)

echo.
echo Установка PyInstaller ...
pip install "pyinstaller>=6.0"
if errorlevel 1 (
    echo [ОШИБКА] pip install pyinstaller
    pause
    exit /b 1
)

echo.
echo Сборка game.spec ^(onefile, без консоли^) ...
pyinstaller --clean --noconfirm game.spec
if errorlevel 1 (
    echo [ОШИБКА] pyinstaller
    pause
    exit /b 1
)

echo.
if exist "dist\ZashchitaOtVrediteley.exe" (
    echo Готово: dist\ZashchitaOtVrediteley.exe
    echo Статистика сохраняется в stats.json рядом с exe при первом запуске.
) else (
    echo Проверьте папку dist\ — exe мог иметь другое имя.
)
echo.
pause
endlocal
