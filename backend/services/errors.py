from fastapi.exceptions import RequestValidationError

HTTP_DETAILS_RU = {
    "Not authenticated": "Требуется авторизация",
    "Unauthorized": "Требуется авторизация",
    "Invalid authentication credentials": "Невалидный токен",
    "Authentication credentials were not provided or are invalid.": "Невалидный токен",
    "Forbidden": "Доступ запрещён",
    "Not Found": "Объект не найден",
    "Method Not Allowed": "Метод не поддерживается",
    "Bad Request": "Некорректный запрос",
    "Conflict": "Конфликт данных",
    "Internal Server Error": "Внутренняя ошибка сервера",
}

FIELD_NAMES_RU = {
    "username": "имя пользователя",
    "email": "электронная почта",
    "password": "пароль",
    "title": "заголовок",
    "content": "текст",
    "image": "изображение",
    "is_paid": "признак платного поста",
    "price": "цена",
    "description": "описание",
    "birth_date": "дата рождения",
    "avatar": "аватар",
    "parent_id": "родительский комментарий",
    "file": "файл",
    "post_id": "номер поста",
    "comment_id": "номер комментария",
    "user_id": "номер пользователя",
}


def translate_http_detail(detail):
    if isinstance(detail, str):
        return HTTP_DETAILS_RU.get(detail, detail)
    return detail


def _field_name(loc: tuple) -> str:
    parts = [str(part) for part in loc if part not in ("body", "query", "path", "header", "cookie")]
    if not parts:
        return "запрос"
    name = FIELD_NAMES_RU.get(parts[0], parts[0])
    rest = parts[1:]
    if rest:
        name += "." + ".".join(FIELD_NAMES_RU.get(part, part) for part in rest)
    return name


def _has_cyrillic(text: str) -> bool:
    return any("\u0400" <= char <= "\u04ff" for char in text)


def _validation_message(error: dict) -> str:
    field = _field_name(tuple(error.get("loc", ())))
    kind = error.get("type", "")
    ctx = error.get("ctx", {})

    if kind == "missing":
        return f"Поле «{field}» обязательно"
    if kind == "string_too_short":
        return f"Поле «{field}» слишком короткое (минимум {ctx.get('min_length')} симв.)"
    if kind == "string_too_long":
        return f"Поле «{field}» слишком длинное (максимум {ctx.get('max_length')} симв.)"
    if kind == "greater_than_equal":
        return f"Поле «{field}» должно быть не меньше {ctx.get('ge')}"
    if kind == "greater_than":
        return f"Поле «{field}» должно быть больше {ctx.get('gt')}"
    if kind == "less_than_equal":
        return f"Поле «{field}» должно быть не больше {ctx.get('le')}"
    if kind == "less_than":
        return f"Поле «{field}» должно быть меньше {ctx.get('lt')}"
    if kind in ("int_parsing", "float_parsing", "int_type", "float_type"):
        return f"Поле «{field}» должно быть числом"
    if kind in ("bool_parsing", "bool_type"):
        return f"Поле «{field}» должно быть логическим значением"
    if kind == "string_type":
        return f"Поле «{field}» должно быть строкой"
    if kind in ("date_parsing", "date_type", "date_from_datetime_parsing"):
        return f"Поле «{field}» должно быть датой в формате ГГГГ-ММ-ДД"
    if kind == "value_error":
        raw_error = str(ctx.get("error", ""))
        if _has_cyrillic(raw_error):
            return raw_error
        if field == "электронная почта":
            return "Укажите корректный адрес электронной почты"
    return f"Некорректное значение поля «{field}»"


def format_validation_errors(exc: RequestValidationError) -> list[dict]:
    return [
        {
            "loc": list(error.get("loc", ())),
            "msg": _validation_message(error),
            "type": error.get("type", "value_error"),
        }
        for error in exc.errors()
    ]
