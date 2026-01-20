"""
Модуль для работы с Google Sheets API
"""
import logging
import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime
from config import Config

logger = logging.getLogger(__name__)


class SheetsManager:
    """Класс для работы с Google Sheets"""
    
    # Области доступа для Google Sheets API
    SCOPES = [
        'https://www.googleapis.com/auth/spreadsheets',
        'https://www.googleapis.com/auth/drive'
    ]
    
    def __init__(self):
        """Инициализация подключения к Google Sheets"""
        self.credentials = None
        self.client = None
        self.sheet = None
        self._initialize()
    
    def _initialize(self):
        """Инициализирует подключение к Google Sheets"""
        try:
            # Загружаем credentials из JSON файла
            self.credentials = Credentials.from_service_account_file(
                Config.GOOGLE_CREDENTIALS_FILE,
                scopes=self.SCOPES
            )
            
            # Создаем клиент gspread
            self.client = gspread.authorize(self.credentials)
            
            # Открываем таблицу (или создаем, если не существует)
            try:
                self.sheet = self.client.open(Config.GOOGLE_SHEET_NAME).sheet1
                logger.info(f"Подключено к таблице: {Config.GOOGLE_SHEET_NAME}")
            except gspread.SpreadsheetNotFound:
                logger.warning(f"Таблица '{Config.GOOGLE_SHEET_NAME}' не найдена. Создаю новую...")
                spreadsheet = self.client.create(Config.GOOGLE_SHEET_NAME)
                self.sheet = spreadsheet.sheet1
                # Создаем заголовки
                self._create_headers()
                logger.info(f"Создана новая таблица: {Config.GOOGLE_SHEET_NAME}")
            
            # Проверяем наличие заголовков
            if not self.sheet.row_values(1):
                self._create_headers()
                
        except FileNotFoundError:
            logger.error(f"Файл {Config.GOOGLE_CREDENTIALS_FILE} не найден!")
            raise
        except Exception as e:
            logger.error(f"Ошибка при инициализации Google Sheets: {e}")
            raise
    
    def _create_headers(self):
        """Создает заголовки в таблице"""
        headers = [
            'Дата и время', 
            'Имя клиента', 
            'Телефон', 
            'Товар', 
            'Количество',
            'Адрес доставки',
            'Способ оплаты',
            'Telegram ID',
            'Username'
        ]
        self.sheet.append_row(headers)
        logger.info("Созданы заголовки таблицы")
    
    def add_request(self, name: str, phone: str, product: str, quantity: str, 
                    address: str, payment_method: str, telegram_id: int, username: str = "") -> bool:
        """
        Добавляет новый заказ в таблицу
        
        Args:
            name: Имя клиента
            phone: Номер телефона
            product: Название товара
            quantity: Количество
            address: Адрес доставки
            payment_method: Способ оплаты
            telegram_id: ID пользователя в Telegram
            username: Username пользователя в Telegram
            
        Returns:
            True если успешно, False если ошибка
        """
        try:
            # Формируем строку данных
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            row = [
                timestamp, 
                name, 
                phone, 
                product, 
                str(quantity),
                address,
                payment_method,
                str(telegram_id),
                username
            ]
            
            # Добавляем в таблицу
            self.sheet.append_row(row)
            logger.info(f"Заказ добавлен: {name} - {product} x{quantity} (ID: {telegram_id})")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка при добавлении заказа в таблицу: {e}")
            return False
    
    def get_stats(self) -> dict:
        """
        Получает статистику по заявкам
        
        Returns:
            Словарь со статистикой
        """
        try:
            all_values = self.sheet.get_all_values()
            # Убираем заголовок
            data_rows = all_values[1:] if len(all_values) > 1 else []
            
            return {
                'total_requests': len(data_rows),
                'last_update': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
        except Exception as e:
            logger.error(f"Ошибка при получении статистики: {e}")
            return {'total_requests': 0, 'last_update': 'N/A'}

