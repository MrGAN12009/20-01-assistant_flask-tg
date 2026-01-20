import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime
from config import Config


class GoogleSheetsManager:
    """Менеджер для работы с Google Sheets"""
    
    SCOPES = [
        'https://www.googleapis.com/auth/spreadsheets',
        'https://www.googleapis.com/auth/drive'
    ]
    
    def __init__(self):
        self.sheet_title = Config.GOOGLE_SHEET_TITLE  # Название таблицы
        self.sheet_name = Config.GOOGLE_SHEET_NAME    # Название листа
        self.client = None
        self.spreadsheet = None
        self._connect()
    
    def _connect(self):
        """Подключение к Google Sheets API"""
        try:
            print(f"📂 Загрузка credentials из: {Config.GOOGLE_CREDENTIALS_FILE}")
            creds = Credentials.from_service_account_file(
                Config.GOOGLE_CREDENTIALS_FILE,
                scopes=self.SCOPES
            )
            self.client = gspread.authorize(creds)
            print(f"✓ Подключение к Google Sheets успешно")
            
            # Ищем таблицу по названию
            print(f"🔍 Поиск таблицы: {self.sheet_title}")
            self.spreadsheet = self.client.open(self.sheet_title)
            print(f"✓ Таблица найдена: {self.spreadsheet.title}")
            
        except FileNotFoundError:
            print(f"✗ Файл credentials не найден: {Config.GOOGLE_CREDENTIALS_FILE}")
            print("Создайте credentials.json в корне проекта")
            raise
        except gspread.exceptions.SpreadsheetNotFound:
            print(f"✗ Таблица '{self.sheet_title}' не найдена")
            print("Убедитесь, что:")
            print("1. Таблица существует")
            print("2. Service Account имеет доступ к таблице")
            print(f"3. Название таблицы точно: '{self.sheet_title}'")
            raise
        except Exception as e:
            print(f"✗ Ошибка подключения к Google Sheets: {e}")
            raise
    
    def save_request(self, name: str, contact: str, request: str) -> bool:
        """
        Сохранение заявки в Google Sheets
        
        Args:
            name: Имя пользователя
            contact: Контактные данные
            request: Описание запроса
            
        Returns:
            bool: Успешность операции
        """
        try:
            # Пытаемся открыть лист, если не существует - создаём
            try:
                worksheet = self.spreadsheet.worksheet(self.sheet_name)
                print(f"✓ Лист '{self.sheet_name}' найден")
            except gspread.exceptions.WorksheetNotFound:
                print(f"📄 Создание нового листа: {self.sheet_name}")
                worksheet = self.spreadsheet.add_worksheet(
                    title=self.sheet_name,
                    rows=1000,
                    cols=10
                )
                # Добавляем заголовки
                worksheet.append_row([
                    'Дата и время',
                    'Имя',
                    'Контакт',
                    'Запрос'
                ])
                print(f"✓ Лист создан с заголовками")
            
            # Добавляем новую строку
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            worksheet.append_row([timestamp, name, contact, request])
            
            print(f"✅ Заявка сохранена: {name}, {contact}")
            return True
            
        except Exception as e:
            print(f"✗ Ошибка сохранения в Google Sheets: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def get_all_requests(self) -> list:
        """
        Получение всех заявок из таблицы
        
        Returns:
            list: Список заявок
        """
        try:
            worksheet = self.spreadsheet.worksheet(self.sheet_name)
            return worksheet.get_all_records()
        except Exception as e:
            print(f"✗ Ошибка чтения из Google Sheets: {e}")
            return []

