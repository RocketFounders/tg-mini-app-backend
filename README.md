# Telegram Mini App Backend

## Ключевые технологии

- **FastAPI** - современный веб-фреймворк для создания API на Python
- **SQLModel** - библиотека для работы с базами данных на основе SQLAlchemy и Pydantic
- **PostgreSQL** - реляционная база данных (через asyncpg)
- **Alembic** - система миграций для баз данных
- **Pydantic** - валидация данных и настроек
- **uvicorn** - ASGI сервер для запуска приложения

## Что такое Telegram Mini App

Telegram Mini App (TWA - Telegram Web App) - это веб-приложение, которое запускается внутри Telegram и имеет доступ к данным пользователя и функциям мессенджера. Mini App позволяет создавать полноценные интерактивные приложения с веб-интерфейсом, не покидая Telegram.

## Архитектура нашего проекта

Наш проект состоит из трех основных компонентов:

1. **Backend API** (этот репозиторий) - FastAPI сервер для обработки данных пользователей
2. **Telegram Bot** - бот для запуска Mini App и обработки команд
3. **Frontend** - React приложение, которое отображается в Telegram

## Настройка и запуск

### Предварительные требования

1. **Python 3.12+**
2. **PostgreSQL** база данных
3. **uv** - менеджер пакетов Python

### Создание и настройка Telegram бота

1. Найдите [@BotFather](https://t.me/botfather) в Telegram
2. Отправьте команду `/newbot`
3. Следуйте инструкциям для создания бота
4. Получите токен бота (BOT_TOKEN)
5. Настройте Mini App командой `/newapp` или через веб-интерфейс
6. Получите URL Mini App

### Настройка переменных окружения

Создайте файл `.env` в корне проекта:

```env
# База данных PostgreSQL
POSTGRES_DSN=postgresql+asyncpg://username:password@localhost:5432/tg_mini_app

# Telegram Bot Token (получить от @BotFather)
BOT_TOKEN=your_bot_token_here

# Режим работы приложения (local/dev/prod)
STAGE=local
```

### Установка зависимостей

```bash
uv sync
```

### Настройка базы данных

1. Создайте базу данных PostgreSQL:
```sql
CREATE DATABASE tg_mini_app;
```

2. Примените миграции:
```bash
uv run alembic upgrade head
```

### Запуск сервера

```bash
uv run fastapi dev app/main.py
```

Сервер будет доступен по адресу: http://localhost:8000

## Реализованный функционал

### API эндпоинты:

- **Автоматическая авторизация** - пользователи авторизуются через Telegram данные
- **GET /api/users/profile** - получение профиля пользователя
- **POST /api/users/profile** - создание профиля пользователя
- **PUT /api/users/profile** - редактирование профиля пользователя
- **GET /api/ping** - проверка связи между ботом и backend с полной авторизацией

### Особенности:

- **Dual Authorization System** - поддержка авторизации как от Frontend (WebApp), так и от Bot
- **Telegram WebApp Auth** - проверка подлинности через `x-telegram-init-data`
- **Bot Token Auth** - проверка подлинности через подписанные токены `x-bot-auth`
- Middleware для проверки подлинности Telegram данных
- Автоматическое создание пользователя при первом входе
- Поддержка социальных сетей в профиле (Instagram, Telegram канал, веб-сайт)
- Безопасная передача данных через Telegram WebApp

### Схема авторизации Bot ↔ Backend:

1. **Бот создает подписанный токен:**
   ```python
   payload = {"telegram_id": "123456789"}
   token = base64(json.dumps(payload)) + "." + hmac_sha256(payload, bot_token)
   ```

2. **Отправляет с заголовком:**
   ```
   x-bot-auth: eyJ0ZWxlZ3JhbV9pZCI6IjEyMzQ1Njc4OSJ9.signature
   ```

3. **Backend проверяет:**
   - Валидность подписи
   - Существование пользователя в базе данных
   - Возвращает данные или ошибку 401/404

### Структура данных пользователя:

- Основная информация: имя, фамилия, username
- Telegram данные: ID, язык, статус Premium
- Социальные сети: Instagram, Telegram канал, веб-сайт
- Дополнительные поля: фото профиля, часовой пояс

## Разработка

### Линтинг и форматирование

```bash
uv run ruff check
uv run ruff format
```

### Типы данных

```bash
uv run mypy app/
```

## Структура проекта

```
app/
├── __init__.py
├── main.py              # Точка входа FastAPI приложения
├── settings.py          # Настройки приложения
├── middlewares.py       # Middleware для аутентификации
├── database/           # Настройка подключения к БД
├── users/              # Модуль пользователей
│   ├── model.py        # SQLModel модели
│   ├── repository.py   # Слой работы с данными
│   ├── service.py      # Бизнес-логика
│   └── router.py       # API роуты
└── utils/              # Утилиты
    ├── database.py     # Хелперы для БД
    ├── errors.py       # Исключения
    └── telegram.py     # Утилиты для работы с Telegram
```