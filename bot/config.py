"""
Модуль для работы с конфигурацией и переменными окружения
"""
import os
from dotenv import load_dotenv

# Загружаем переменные окружения из .env файла
load_dotenv()


class Config:
    """Класс для хранения конфигурации приложения"""
    
    # Telegram Bot Token
    TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
    
    # OpenAI API Key
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    
    # Google Sheets настройки
    GOOGLE_CREDENTIALS_FILE = os.getenv('GOOGLE_CREDENTIALS_FILE', 'credentials.json')
    GOOGLE_SHEET_NAME = os.getenv('GOOGLE_SHEET_NAME', 'Заявки от клиентов')
    
    @staticmethod
    def validate():
        """Проверяет наличие всех необходимых переменных окружения"""
        required_vars = {
            'TELEGRAM_BOT_TOKEN': Config.TELEGRAM_BOT_TOKEN,
            'OPENAI_API_KEY': Config.OPENAI_API_KEY,
        }
        
        missing = [var for var, value in required_vars.items() if not value]
        
        if missing:
            raise ValueError(
                f"Отсутствуют обязательные переменные окружения: {', '.join(missing)}\n"
                f"Создайте файл .env и добавьте необходимые ключи."
            )
        
        return True

