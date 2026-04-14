# Кейс 4 — «Защита от вредителей»

Мини-игра в жанре аркада/кликер: нужно кликать по жукам, которые ползут к кусту картофеля в центре поля.

## Состав проекта
- `main.py` — исходный код игры
- `requirements.txt` — зависимости
- `INSTRUCTION.md` — инструкция по запуску
- `PRESENTATION.md` — текст презентации
- `run_game.sh` — исполняемый скрипт запуска

## Быстрый старт
```bash
python -m pip install -r requirements.txt
python main.py
```

## Сборка `.exe` на Windows
1. Клонируйте репозиторий (все PNG/JPG из корня должны лежать рядом с `main.py`).
2. Запустите **`build_windows.bat`** двойным щелчком или из `cmd` в корне проекта.
3. Готовый файл: **`dist\ZashchitaOtVrediteley.exe`** (onefile, без консольного окна).
4. Файл **`stats.json`** создаётся рядом с exe при игре (не внутри exe).

Ручная сборка: `pip install -r requirements.txt pyinstaller` → `pyinstaller --clean --noconfirm game.spec`.
