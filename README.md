# Qadam ENT

## Запуск
    cd site
    python3 -m http.server 8000
Открыть http://localhost:8000
(Открывать index.html двойным кликом нельзя — браузер не даст загрузить bank.json.)

## Файлы
- site/index.html   — разметка и стили
- site/app.js       — вся логика (тесты, подсчёт баллов, ошибки, аналитика, рейтинг, AI)
- site/bank.json    — 1013 вопросов
- site/content.json — теория, даты, личности, термины

## Пересобрать базу вопросов
    cd generator
    python3 content.py ../site/content.json
    python3 build.py ../site/bank.json
    pip install sympy && python3 verify.py ../site/bank.json   # проверка ответов по математике
История — вручную в hist_data.py; математика — gen_math.py; информатика — gen_inf.py.

## Важно
Вне Claude данные хранятся в localStorage браузера. Рейтинг между учениками и AI-помощник
работают только внутри Claude; для своего сервера нужен бэкенд (например, Supabase).
