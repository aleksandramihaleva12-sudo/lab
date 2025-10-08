### Onboarding (MVP)

Добро пожаловать! Это краткая инструкция по запуску и проверке MVP. Полные детали — в `vision.md`, правила — в `conventions.md`, процесс — в `workflow.md`.

### Быстрый старт
1) Установить зависимости:
```
pip install -r requirements.txt
```
2) Задать переменные окружения:
```
set OPENAI_API_KEY=...   # Windows PowerShell: $env:OPENAI_API_KEY="..."
set FLASK_SECRET_KEY=... # опционально в dev
```
3) Запустить приложение:
```
python app.py
```
4) Открыть http://localhost:5000

### Проверка функционала
- Регистрация → Вход
- Загрузка фото на главной → дождаться анализа → запись появится в дневнике
- Проверить сводку за сегодня (калории, приёмов пищи)
- Выйти и зайти снова

### Деплой на Replit
- Импортировать репозиторий в Replit
- Добавить Secrets: `OPENAI_API_KEY`, `FLASK_SECRET_KEY`
- Команда запуска: `python app.py`


