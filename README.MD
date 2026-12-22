# Cash-Watch

Небольшое веб-приложение с лентой постов на **FastAPI** (backend) и **React + Vite** (frontend). Данные хранятся в SQLite.

## Возможности

- Регистрация и вход по email/паролю (JWT).
- Лента постов: создание, просмотр, редактирование своих постов.
- Изображение к посту загружается файлом (PNG/JPEG/GIF/WebP, до 5 МБ).
- Платные/бесплатные посты (цена у платного поста).
- Лайки: один раз на пост от пользователя (повторный запрос не снимает лайк).
- Комментарии под постом: добавление, удаление (свой комментарий или автор поста может удалить).
- Ответы на комментарии: ветка плоская (ответ всегда привязывается к корневому комментарию ветки), при ответе автоматически подставляется `@ник`.
- Профиль в модальном окне: просмотр своего/чужого профиля, редактирование `username`, `description`, `birth_date`, аватара (загрузка файла).
- Просмотр профиля автора по клику на имя в посте/комментарии.
- У платных постов текст и картинка скрыты до покупки. Автор и администратор видят их всегда.
- Покупка платного поста (без реальной оплаты) и история покупок и продаж.
- Загруженные файлы отдаются backend'ом из `/uploads/...` (в dev фронт обращается через `/api/uploads/...`).

## Стек

- Backend: FastAPI, SQLAlchemy, SQLite, PyJWT, bcrypt, python-multipart.
- Frontend: React 19, Vite 8, lucide-react.

## Структура проекта

```text
Cash-Watch/
├── backend/                  # FastAPI API
│   ├── main.py               # Создание приложения и подключение роутеров
│   ├── make_admin.py         # Выдать или снять права администратора
│   ├── config/
│   │   ├── database.py       # Подключение к SQLite + лёгкая проверка схемы
│   │   └── settings.py       # Ключ, срок токена, настройки загрузки
│   ├── routes/               # Эндпоинты
│   │   ├── auth.py           # /register, /login
│   │   ├── profile.py        # /profile, /users/{id}/profile
│   │   ├── posts.py          # /posts
│   │   ├── comments.py       # комментарии
│   │   ├── likes.py          # лайки
│   │   ├── purchases.py      # покупка и история
│   │   └── uploads.py        # загрузка картинок
│   ├── services/             # Логика, которую используют роуты
│   │   ├── auth.py           # пароли, токены, текущий пользователь
│   │   ├── posts.py          # вывод поста и скрытие платного содержимого
│   │   ├── comments.py       # ветки комментариев
│   │   ├── profile.py        # сборка профиля
│   │   └── purchases.py      # выборка истории
│   ├── models/               # Модели базы данных
│   ├── schemes/              # Pydantic-схемы
│   ├── tests/                # Автотесты backend
│   ├── static/uploads/       # Загруженные изображения (создаётся автоматически)
│   └── venv/                 # Виртуальное окружение (если создано)
├── frontend/
│   └── paywall-project/      # React + Vite приложение
│       ├── src/              # Компоненты, страницы, api.js
│       └── tests/            # Автотесты frontend
├── database.db               # Файл SQLite (используется при запуске из корня проекта)
└── README.MD
```

## Требования

- Python 3.10 или новее
- Node.js `20.19+` или `22.12+` и npm
- SQLite (встроен в Python)

## 1. Запуск backend

Все команды выполняйте из **корня проекта**.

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
python -m pip install -r requirements.txt
```

Если PowerShell блокирует запуск скрипта активации, выполните один раз в текущей сессии:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

### Запуск API

```powershell
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

Полезно добавить `-B`, чтобы Python не создавал `__pycache__`:

```powershell
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000 -B
```

После запуска доступны:

- Swagger UI: http://127.0.0.1:8000/docs
- OpenAPI-схема: http://127.0.0.1:8000/openapi.json

`database.db` будет создан/использован в текущей рабочей директории (поэтому запускайте из корня проекта). При старте backend выполняет лёгкую проверку схемы и добавляет недостающие поля/таблицы для текущей версии (`likes`, `users.birth_date`, `comments.parent_id`).

> Важно: запускайте `uvicorn` из корня проекта. Команда `uvicorn main:app --reload` из папки `backend` некорректна для этого проекта и может привести к ошибке прокси `502` на фронтенде.

## Администратор

Админские функции есть только в консоли, отдельного интерфейса и API для управления правами нет. Флаг `is_admin` даёт ровно одно преимущество: администратор видит текст и картинку любого платного поста без покупки (`backend/services/posts.py`).

Сначала зарегистрируйте аккаунт, затем из корня проекта:

```powershell
python -m backend.make_admin you@example.com
python -m backend.make_admin you@example.com --remove
```

## 2. Запуск frontend

Откройте второй терминал и выполните:

```powershell
cd frontend\paywall-project
npm install
npm run dev
```

Откройте в браузере:

```text
http://localhost:5173
```

Vite проксирует запросы `/api/*` на `http://127.0.0.1:8000` (префикс `/api` отбрасывается). Поэтому backend должен быть запущен на порту `8000`.

## Основные API-эндпоинты

### Авторизация / профиль

- `POST /register` — регистрация (корректный email, пароль от 8 символов и до 72 байт в UTF-8), возвращает JWT.
- `POST /login` — вход по форме `application/x-www-form-urlencoded` (`username` = email, `password`), возвращает JWT. Именно эту форму ожидает кнопка **Authorize** в Swagger; пароль не попадает в адрес запроса.
- `GET /profile` — текущий пользователь.
- `PUT /profile` — обновление профиля (`username`, `description`, `birth_date`, `avatar`).
- `GET /users/{user_id}/profile` — профиль пользователя с его постами.

### Посты / лайки / комментарии

- `GET /posts` — лента постов (с `likes_count`, `comments_count`, `liked_by_me`).
- `POST /posts` — создать пост.
- `PUT /posts/{post_id}` — редактировать свой пост.
- `DELETE /posts/{post_id}` — удалить свой пост.
- `POST /posts/{post_id}/like` — поставить лайк (идемпотентно).
- `GET /posts/{post_id}/comments` — комментарии поста деревом (`replies`).
- `POST /posts/{post_id}/comments` — добавить комментарий/ответ (`parent_id`).
- `DELETE /comments/{comment_id}` — удалить комментарий (автор комментария или автор поста).

### Покупки

- `POST /posts/{post_id}/buy` — купить платный пост.
- `GET /purchases` — история: `bought` (купил) и `sold` (продал). Цена фиксируется в момент покупки; сделать уже купленный пост бесплатным нельзя (цену менять можно).

### Загрузка файлов

- `POST /uploads/image` — загрузка изображения (multipart `file`), возвращает `{ "filename": "..." }`.
- `GET /uploads/{filename}` — получение загруженного файла (статическая раздача).

## Автотесты

Backend (из корня проекта):

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest backend/tests
```

Frontend:

```powershell
cd frontend\paywall-project
npm install
npm test
```

## Остановка

В каждом терминале нажмите `Ctrl + C`.

## Сборка frontend для production

```powershell
cd frontend\paywall-project
npm run build
npm run preview
```

## Частые проблемы

| Проблема | Решение |
|---|---|
| `ModuleNotFoundError: No module named 'backend'` | Запустите `uvicorn` из корня проекта |
| `502` при регистрации/входе на фронтенде | Проверьте, что backend запущен на `127.0.0.1:8000` и команда запуска корректна (`backend.main:app`, не `main:app`) |
| `npm run dev` не запускается | Установите Node.js версии `20.19+` или `22.12+` и выполните `npm install` |
| `AttributeError: module 'jwt' has no attribute 'encode'` | В окружении установлен не тот пакет `jwt`; используйте `PyJWT` из `backend\venv` |
| Порт `8000` или `5173` занят | Остановите старый процесс или выберите другой порт |
| Не виден `database.db` | Убедитесь, что backend запущен из корня проекта |

## Примечание по безопасности

Секретный ключ для подписи JWT не хранится в репозитории: он читается из переменной окружения `SECRET_KEY`, а если её нет — из локального файла `backend/.secret_key` (создаётся автоматически и добавлен в `.gitignore`). Токены действуют 1 час.

В PowerShell задать ключ можно так:

```powershell
$env:SECRET_KEY = "мой-длинный-секретный-ключ-не-менее-32-байт"
```

Перед реальным деплоем обязательно задайте `SECRET_KEY` через переменные окружения; не используйте локальный файл и не коммитьте его.
