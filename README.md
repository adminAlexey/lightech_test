## Установка и активация виртуального окружения

```bash
python -m venv venv
# macOS/Linux:
source venv/bin/activate
# Windows
venv\Scripts\activate.bat
```

## Установка зависимостей

```bash
poetry install --no-root
```

## Настройка подключения к БД
Отредактируйте файл settings.py:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'balance_api',
        'USER': 'balance_user',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

## Применение миграций

```python
python manage.py migrate
```

## Запуск сервера

```bash
python manage.py runserver
```

## Тестирование API
```bash
curl -X GET http://127.0.0.1:8000/api/balance/ -H "Authorization: Token YOUR_TOKEN"
curl -X POST http://127.0.0.1:8000/api/topup/ -H "Authorization: Token YOUR_TOKEN" -H "Content-Type: application/json" -d "{\"amount\": 100}"
curl -X POST http://127.0.0.1:8000/api/transfer/ -H "Authorization: Token YOUR_TOKEN" -H "Content-Type: application/json" -d "{\"user_id\": 2, \"amount\": 505}"
```