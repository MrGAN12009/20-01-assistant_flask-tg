# AI Ассистент для сайта

Полнофункциональный AI-ассистент с чат-виджетом для сбора заявок с пользователей и автоматическим сохранением в Google Sheets.

## Технологии

- **Backend**: Flask (Python)
- **AI**: OpenAI API (GPT-4o-mini)
- **Database**: Google Sheets API
- **Frontend**: HTML5, CSS3, Vanilla JavaScript

## Возможности

- 💬 Интерактивный чат-виджет на сайте
- 🤖 Умный AI-ассистент с контекстным диалогом
- 📝 Последовательный сбор данных: имя, контакт, описание запроса
- 📊 Автоматическое сохранение заявок в Google Sheets
- 🎨 Современный минималистичный дизайн
- 📱 Адаптивная вёрстка для всех устройств
- ⚡ Готов к деплою на VPS

## Структура проекта

```
flask/
├── main.py              # Flask backend и API endpoints
├── ai_logic.py          # Логика работы с OpenAI
├── sheets.py            # Интеграция с Google Sheets
├── config.py            # Конфигурация приложения
├── requirements.txt     # Зависимости Python
├── .env                 # Переменные окружения (создать вручную)
├── credentials.json     # Google Sheets credentials (создать вручную)
├── static/
│   ├── style.css        # Стили лендинга и чата
│   ├── chat.js          # JavaScript для чат-виджета
│   └── index.html       # (опционально, если не используется templates)
└── templates/
    └── index.html       # HTML лендинг
```

## Установка и настройка

### 1. Клонирование и установка зависимостей

```bash
cd flask
pip install -r requirements.txt
```

### 2. Создание файла .env

Создайте файл `.env` в корне папки `flask/`:

```env
# Flask настройки
SECRET_KEY=your-secret-key-here-generate-random-string
DEBUG=True
HOST=127.0.0.1
PORT=5000

# OpenAI API
OPENAI_API_KEY=sk-ваш-openai-ключ
OPENAI_MODEL=gpt-4o-mini

# Google Sheets
GOOGLE_CREDENTIALS_FILE=credentials.json
GOOGLE_SHEET_TITLE=Название вашей Google таблицы
GOOGLE_SHEET_NAME=Заявки
```

### 3. Настройка OpenAI API

1. Получите API ключ на https://platform.openai.com/api-keys
2. Добавьте ваш OpenAI API ключ в `.env`:
   ```
   OPENAI_API_KEY=sk-ваш-ключ-здесь
   ```

### 4. Настройка Google Sheets API

1. **Создайте проект в Google Cloud Console**
   - Перейдите в [Google Cloud Console](https://console.cloud.google.com/)
   - Создайте новый проект

2. **Включите необходимые API**
   - Google Sheets API
   - Google Drive API

3. **Создайте Service Account**
   - IAM & Admin → Service Accounts → Create Service Account
   - Укажите имя (например, "ai-assistant-bot")
   - Создайте и скачайте JSON ключ
   - Переименуйте скачанный файл в `credentials.json`
   - Поместите `credentials.json` в папку `flask/`

4. **Создайте Google Таблицу**
   - Откройте [Google Sheets](https://sheets.google.com/)
   - Создайте новую таблицу
   - Дайте ей понятное название, например: "AI Ассистент - Заявки"

5. **Дайте доступ Service Account к таблице**
   - Откройте файл `credentials.json`
   - Найдите строку `"client_email": "что-то@что-то.iam.gserviceaccount.com"`
   - Скопируйте этот email
   - Откройте вашу Google Таблицу
   - Нажмите "Настройки доступа" (Share)
   - Добавьте скопированный email с правами **Редактор**

6. **Настройте .env**
   - В файле `.env` укажите:
     ```
     GOOGLE_SHEET_TITLE=AI Ассистент - Заявки
     ```
   - Название должно точно совпадать с названием вашей таблицы!

### 5. Запуск приложения

```bash
python main.py
```

Приложение будет доступно по адресу: `http://localhost:5000`

## Деплой на VPS

### Вариант 1: Простой запуск с Gunicorn

```bash
# Установите Gunicorn
pip install gunicorn

# Запустите приложение
gunicorn -w 4 -b 0.0.0.0:5000 main:app
```

### Вариант 2: С использованием systemd (Ubuntu/Debian)

1. Создайте файл сервиса:
   ```bash
   sudo nano /etc/systemd/system/ai-assistant.service
   ```

2. Добавьте конфигурацию:
   ```ini
   [Unit]
   Description=AI Assistant Web App
   After=network.target

   [Service]
   User=www-data
   WorkingDirectory=/path/to/flask
   Environment="PATH=/path/to/flask/venv/bin"
   ExecStart=/path/to/flask/venv/bin/gunicorn -w 4 -b 0.0.0.0:5000 main:app

   [Install]
   WantedBy=multi-user.target
   ```

3. Запустите сервис:
   ```bash
   sudo systemctl start ai-assistant
   sudo systemctl enable ai-assistant
   ```

### Вариант 3: С Nginx (рекомендуется)

1. Установите Nginx:
   ```bash
   sudo apt update
   sudo apt install nginx
   ```

2. Создайте конфигурацию:
   ```bash
   sudo nano /etc/nginx/sites-available/ai-assistant
   ```

3. Добавьте:
   ```nginx
   server {
       listen 80;
       server_name ваш-домен.com;

       location / {
           proxy_pass http://127.0.0.1:5000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

4. Активируйте:
   ```bash
   sudo ln -s /etc/nginx/sites-available/ai-assistant /etc/nginx/sites-enabled/
   sudo nginx -t
   sudo systemctl restart nginx
   ```

## API Endpoints

### `POST /api/chat/start`
Начало новой сессии чата.

**Response:**
```json
{
  "session_id": "uuid",
  "message": "Приветственное сообщение"
}
```

### `POST /api/chat/message`
Отправка сообщения в чат.

**Request:**
```json
{
  "session_id": "uuid",
  "message": "Текст сообщения"
}
```

**Response:**
```json
{
  "message": "Ответ ассистента",
  "is_complete": false
}
```

### `GET /health`
Проверка работоспособности сервера.

## Архитектура

### Backend (main.py)
- Flask сервер с REST API
- Управление сессиями чата
- Координация между AI и Google Sheets

### AI Logic (ai_logic.py)
- Интеграция с OpenAI API
- Системный промпт для управления диалогом
- Определение момента завершения сбора данных

### Google Sheets (sheets.py)
- Авторизация через Service Account
- Автоматическое создание листов
- Сохранение заявок с временными метками

### Frontend
- **index.html**: Лендинг + чат-виджет
- **style.css**: Современный тёмный дизайн
- **chat.js**: Управление чатом, AJAX запросы

## Поведение ассистента

AI-ассистент:
- ✅ Ведёт вежливый консультативный диалог
- ✅ Задаёт уточняющие вопросы
- ✅ Последовательно собирает: имя, контакт, описание
- ✅ Отвечает коротко и по делу
- ✅ Не раскрывает технические детали
- ✅ Сохраняет данные только после полного сбора информации

## Безопасность

- Храните `.env` и `credentials.json` в `.gitignore`
- Используйте сильный `SECRET_KEY` в продакшене
- Включите HTTPS на VPS
- Регулярно обновляйте зависимости
- Ограничьте доступ к Google Sheets только необходимым аккаунтам

## Troubleshooting

### Ошибка "OPENAI_API_KEY not found"
- Проверьте наличие `.env` файла в папке `flask/`
- Убедитесь, что `OPENAI_API_KEY` указан правильно

### Ошибка "Google Sheets credentials not found"
- Убедитесь, что `credentials.json` находится в папке `flask/`
- Проверьте права доступа к файлу

### Ошибка "Таблица не найдена" (SpreadsheetNotFound)
- Проверьте, что в `.env` правильно указано название таблицы (`GOOGLE_SHEET_TITLE`)
- Убедитесь, что название совпадает ТОЧНО (с учётом регистра и пробелов)
- Проверьте, что Service Account email добавлен в настройки доступа таблицы

### Ошибка "Permission denied" при записи в Google Sheets
- Проверьте, что Service Account email добавлен в настройках доступа таблицы
- Убедитесь, что у него права "Редактор" (не "Читатель")

## Лицензия

Проект создан в образовательных целях.

## Автор

AI Assistant Project 2026

