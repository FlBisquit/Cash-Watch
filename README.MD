# Cash-Watch

Веб-приложение с бэкендом на **FastAPI** и фронтендом на **React + Vite**. Данные хранятся в SQLite.

## Требования

- Python 3.10 или новее
- Node.js `20.19+` или `22.12+` и npm
- SQLite — не нужно устанавливать отдельно, используется файл `database.db`

## Структура проекта

```text
Cash-Watch/
├── backend/                  # FastAPI API
│   ├── main.py               # точка входа бэкенда
│   ├── config/database.py    # подключение к SQLite
│   ├── models/               # модели базы данных
│   ├── schemes/              # Pydantic-схемы
│   └── venv/                 # виртуальное окружение (если уже создано)
├── frontend/
│   └── paywall-project/      # React + Vite приложение
└── database.db               # создаётся автоматически при первом запуске API
```

## 1. Запуск бэкенда

Все команды ниже выполняются **из корня проекта**.

### Если виртуальное окружение уже есть

PowerShell:

```powershell
.\backend\venv\Scripts\Activate.ps1
```

CMD:

```cmd
backend\venv\Scripts\activate.bat
```

### Если виртуального окружения нет

PowerShell:

```powershell
py -3 -m venv backend\venv
.\backend\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install fastapi uvicorn sqlalchemy bcrypt pyjwt python-multipart
```

Если PowerShell запрещает запуск скрипта активации, выполните перед активацией:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

### Запуск API

```powershell
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

После запуска проверьте:

- Swagger UI: http://127.0.0.1:8000/docs
- OpenAPI-схема: http://127.0.0.1:8000/openapi.json

База данных `database.db` будет создана автоматически при первом запуске.

> Важно: запускайте `uvicorn` именно из корня проекта, иначе Python не сможет импортировать пакет `backend`, а SQLite создаст файл базы в другой папке.

## 2. Запуск фронтенда

Откройте второй терминал и перейдите в папку фронтенда:

```powershell
cd frontend\paywall-project
npm install
npm run dev
```

Откройте в браузере:

```text
http://localhost:5173
```

Vite настроен так, что запросы к `/api` проксируются на `http://127.0.0.1:8000`. Поэтому бэкенд должен быть запущен первым.

## Остановка

В каждом терминале нажмите `Ctrl + C`.

## Сборка фронтенда для production

```powershell
cd frontend\paywall-project
npm run build
npm run preview
```

## Частые проблемы

| Проблема | Решение |
|---|---|
| `ModuleNotFoundError: No module named 'backend'` | Запустите `uvicorn` из корня проекта |
| Во фронтенде ошибка «Сервер не отвечает» | Проверьте, что API запущен на порту `8000` |
| `npm run dev` не запускается | Установите Node.js версии `20.19+` или `22.12+` и выполните `npm install` |
| Порт `8000` или `5173` занят | Остановите другое приложение или укажите другой порт |
| Не создался `database.db` | Проверьте, что бэкенд запущен из корня проекта |

## Безопасность

В файле `backend/main.py` используется временный ключ `SECRET_KEY = "change-this-secret-key"`. Перед развёртыванием в продакшене замените его на случайный секретный ключ и храните его в переменных окружения.
