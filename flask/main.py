from flask import Flask, render_template, request, jsonify, session
from config import Config
from ai_logic import AIAssistant
from sheets import GoogleSheetsManager
import uuid


app = Flask(__name__, static_folder='static', static_url_path='/static')
app.config.from_object(Config)

# Инициализация компонентов
try:
    Config.validate()
    print("✓ Конфигурация проверена")
    
    ai_assistant = AIAssistant()
    print("✓ AI Ассистент инициализирован")
    
    sheets_manager = GoogleSheetsManager()
    print("✓ Google Sheets Manager инициализирован")
    
    print("✓ Все компоненты инициализированы успешно")
except Exception as e:
    import traceback
    print(f"✗ Ошибка инициализации: {e}")
    traceback.print_exc()
    exit(1)

# Хранилище сессий чата (в продакшене использовать Redis)
chat_sessions = {}


@app.route('/')
def index():
    """Главная страница"""
    return render_template('index.html')


@app.route('/api/chat/start', methods=['POST'])
def start_chat():
    """Начало новой сессии чата"""
    session_id = str(uuid.uuid4())
    chat_sessions[session_id] = {
        'history': [],
        'completed': False
    }
    
    # Первое приветственное сообщение
    initial_message = {
        "role": "assistant",
        "content": "Здравствуйте! Я AI-ассистент. Чем могу помочь?"
    }
    
    chat_sessions[session_id]['history'].append(initial_message)
    
    return jsonify({
        'session_id': session_id,
        'message': initial_message['content']
    })


@app.route('/api/chat/message', methods=['POST'])
def send_message():
    """Отправка сообщения в чат"""
    data = request.json
    session_id = data.get('session_id')
    user_message = data.get('message', '').strip()
    
    if not session_id or session_id not in chat_sessions:
        return jsonify({'error': 'Invalid session'}), 400
    
    if not user_message:
        return jsonify({'error': 'Empty message'}), 400
    
    # Проверяем, не завершена ли уже сессия
    if chat_sessions[session_id]['completed']:
        return jsonify({
            'message': 'Заявка уже принята. Спасибо!',
            'is_complete': True
        })
    
    # Добавляем сообщение пользователя в историю
    chat_sessions[session_id]['history'].append({
        "role": "user",
        "content": user_message
    })
    
    # Получаем ответ от AI
    result = ai_assistant.chat(chat_sessions[session_id]['history'])
    
    # Добавляем ответ ассистента в историю
    chat_sessions[session_id]['history'].append({
        "role": "assistant",
        "content": result['response']
    })
    
    # Если заявка завершена, сохраняем в Google Sheets
    if result['is_complete'] and result['data']:
        chat_sessions[session_id]['completed'] = True
        
        print(f"📝 Сохранение заявки: {result['data']}")
        
        success = sheets_manager.save_request(
            name=result['data']['name'],
            contact=result['data']['contact'],
            request=result['data']['request']
        )
        
        if success:
            print("✅ Заявка успешно сохранена в Google Sheets")
        else:
            print("⚠ Не удалось сохранить заявку в Google Sheets")
    
    return jsonify({
        'message': result['response'],
        'is_complete': result['is_complete']
    })


@app.route('/health')
def health():
    """Проверка работоспособности"""
    return jsonify({'status': 'ok'})


if __name__ == '__main__':
    print(f"🚀 Запуск сервера на http://{Config.HOST}:{Config.PORT}")
    app.run(
        host=Config.HOST,
        port=Config.PORT,
        debug=Config.DEBUG
    )

