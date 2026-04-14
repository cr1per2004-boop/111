# Инструкция по запуску

## 1) Требования
- Python 3.10+  
- ОС: Linux / Windows / macOS

## 2) Установка зависимостей
```bash
python -m pip install -r requirements.txt
```

## 3) Запуск игры
```bash
python main.py
```

## 4) Управление
- Левая кнопка мыши по жуку: раздавить жука (+10 очков)
- `R` после поражения: начать заново
- Закрыть окно: выход из игры

## 5) Правка авторства перед сдачей
В файле `main.py` замените значения:
- `AUTHOR_NAME`
- `AUTHOR_SCHOOL`

## 6) Сборка исполняемого файла (опционально)
```bash
python -m pip install pyinstaller
pyinstaller --onefile --windowed --name pest_defense main.py
```
Готовый исполняемый файл появится в папке `dist/`.
