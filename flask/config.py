import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Конфигурация приложения"""
    
    # Flask
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'
    HOST = os.getenv('HOST', '0.0.0.0')
    PORT = int(os.getenv('PORT', 5000))
    
    # OpenAI
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-4o-mini')
    
    # Google Sheets
    GOOGLE_CREDENTIALS_FILE = os.getenv('GOOGLE_CREDENTIALS_FILE', 'credentials.json')
    GOOGLE_SHEET_TITLE = os.getenv('GOOGLE_SHEET_TITLE')  # Название таблицы
    GOOGLE_SHEET_NAME = os.getenv('GOOGLE_SHEET_NAME', 'Заявки')  # Название листа
    
    @staticmethod
    def validate():
        """Проверка наличия обязательных переменных"""
        required = {
            'OPENAI_API_KEY': Config.OPENAI_API_KEY,
            'GOOGLE_SHEET_TITLE': Config.GOOGLE_SHEET_TITLE,
        }
        
        missing = [key for key, value in required.items() if not value]
        
        if missing:
            raise ValueError(
                f"Отсутствуют обязательные переменные окружения: {', '.join(missing)}"
            )

