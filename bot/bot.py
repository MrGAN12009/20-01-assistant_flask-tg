"""
Главный модуль Telegram-бота с ИИ-ассистентом для сбора заявок
"""
import logging
import telebot
from telebot import types
from config import Config
from ai_logic import AIAssistant
from sheets import SheetsManager

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bot.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Хранилище для истории диалогов пользователей
# Формат: {user_id: [{"role": "user", "content": "..."}, ...]}
user_conversations = {}


def main():
    """Основная функция запуска бота"""
    
    # Проверяем конфигурацию
    try:
        Config.validate()
        logger.info("Конфигурация успешно загружена")
    except ValueError as e:
        logger.error(f"Ошибка конфигурации: {e}")
        return
    
    # Инициализируем компоненты
    try:
        bot = telebot.TeleBot(Config.TELEGRAM_BOT_TOKEN)
        ai_assistant = AIAssistant()
        sheets_manager = SheetsManager()
        logger.info("Все компоненты успешно инициализированы")
    except Exception as e:
        logger.error(f"Ошибка при инициализации компонентов: {e}")
        return
    
    @bot.message_handler(commands=['start'])
    def handle_start(message):
        """Обработчик команды /start"""
        user_id = message.from_user.id
        username = message.from_user.first_name or "друг"
        
        # Сбрасываем историю диалога
        user_conversations[user_id] = []
        
        welcome_message = (
            f"Здравствуйте, {username}! 👋\n\n"
            "Добро пожаловать в интернет-магазин компьютерной техники **TechStore**!\n\n"
            "Я — ваш персональный консультант. Помогу:\n"
            "✅ Подобрать идеальный монитор\n"
            "✅ Ответить на вопросы о характеристиках\n"
            "✅ Оформить заказ с доставкой\n\n"
            "🎯 У нас в наличии 10 топовых моделей мониторов для игр, работы и творчества.\n\n"
            "Для каких целей вы ищете монитор? Или хотите посмотреть весь каталог?"
        )
        
        bot.send_message(message.chat.id, welcome_message, parse_mode='Markdown')
        logger.info(f"Новый клиент: {username} (ID: {user_id})")
    
    @bot.message_handler(commands=['new'])
    def handle_reset(message):
        """Обработчик команды /new - начать новый диалог"""
        user_id = message.from_user.id
        user_conversations[user_id] = []
        
        bot.send_message(
            message.chat.id,
            "🔄 Диалог сброшен. Начнём заново!\n\n"
            "Для каких целей вы ищете монитор? Или хотите посмотреть каталог?"
        )
        logger.info(f"Клиент {user_id} начал новый диалог")
    
    @bot.message_handler(commands=['help'])
    def handle_help(message):
        """Обработчик команды /help"""
        help_text = (
            "📋 <b>Доступные команды:</b>\n\n"
            "/start - начать новый диалог\n"
            "/new - сбросить текущий диалог и начать заново\n"
            "/help - показать эту справку\n\n"
            "<b>Как это работает:</b>\n"
            "1️⃣ Расскажите, какой монитор вам нужен\n"
            "2️⃣ Я помогу выбрать из 10 моделей в наличии\n"
            "3️⃣ Оформим заказ и доставку\n\n"
            "<i>Просто пишите мне, как живому консультанту! 😊</i>"
        )
        bot.send_message(message.chat.id, help_text, parse_mode='HTML')
    
    @bot.message_handler(func=lambda message: True)
    def handle_message(message):
        """Обработчик всех текстовых сообщений"""
        user_id = message.from_user.id
        user_text = message.text
        
        # Инициализируем историю, если это первое сообщение
        if user_id not in user_conversations:
            user_conversations[user_id] = []
        
        # Добавляем сообщение пользователя в историю
        user_conversations[user_id].append({
            "role": "user",
            "content": user_text
        })
        
        logger.info(f"Сообщение от {user_id}: {user_text}")
        
        # Отправляем "печатает..."
        bot.send_chat_action(message.chat.id, 'typing')
        
        # Получаем ответ от ИИ
        assistant_response, is_complete = ai_assistant.get_response(
            user_conversations[user_id]
        )
        
        # Добавляем ответ ассистента в историю
        user_conversations[user_id].append({
            "role": "assistant",
            "content": assistant_response
        })
        
        # Отправляем ответ пользователю
        bot.send_message(message.chat.id, assistant_response)
        
        # Если заказ готов — сохраняем в Google Sheets
        if is_complete:
            logger.info(f"Заказ от клиента {user_id} готов. Сохраняю в таблицу...")
            
            # Извлекаем данные из диалога
            data = ai_assistant.extract_data_from_history(user_conversations[user_id])
            
            # Получаем username клиента
            telegram_username = f"@{message.from_user.username}" if message.from_user.username else ""
            
            # Сохраняем в Google Sheets
            success = sheets_manager.add_request(
                name=data.get('name', 'Не указано'),
                phone=data.get('phone', 'Не указано'),
                product=data.get('product', 'Не указано'),
                quantity=data.get('quantity', '1'),
                address=data.get('address', 'Не указано'),
                payment_method=data.get('payment_method', 'Не указано'),
                telegram_id=user_id,
                username=telegram_username
            )
            
            if success:
                bot.send_message(
                    message.chat.id,
                    "✅ Отлично! Ваш заказ успешно оформлен!\n\n"
                    "📦 Доставка: 2-5 рабочих дней\n"
                    "📞 Наш менеджер свяжется с вами в ближайшее время для подтверждения.\n\n"
                    "Спасибо за покупку в TechStore! 🎉\n\n"
                    "Хотите заказать ещё что-то? Нажмите /start"
                )
                logger.info(f"Заказ от {user_id} успешно сохранен: {data.get('product')}")
            else:
                bot.send_message(
                    message.chat.id,
                    "❌ Извините, возникла техническая ошибка при оформлении заказа.\n"
                    "Пожалуйста, попробуйте позже или напишите нам напрямую в поддержку."
                )
                logger.error(f"Не удалось сохранить заказ от {user_id}")
            
            # Сбрасываем историю диалога
            user_conversations[user_id] = []
    
    # Запускаем бота
    logger.info("🚀 Бот запущен и готов к работе!")
    try:
        bot.infinity_polling(timeout=60, long_polling_timeout=60)
    except Exception as e:
        logger.error(f"Критическая ошибка бота: {e}")


if __name__ == "__main__":
    main()

