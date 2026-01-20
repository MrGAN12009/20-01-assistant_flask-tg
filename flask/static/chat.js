// Состояние чата
let chatState = {
    sessionId: null,
    isOpen: false,
    isWaiting: false
};

// Инициализация чата при загрузке страницы
document.addEventListener('DOMContentLoaded', () => {
    console.log('Chat widget initialized');
});

// Открыть/закрыть чат
function toggleChat() {
    const chatWindow = document.getElementById('chat-window');
    const chatBubble = document.getElementById('chat-bubble');
    
    chatState.isOpen = !chatState.isOpen;
    
    if (chatState.isOpen) {
        chatWindow.classList.add('active');
        chatBubble.style.display = 'none';
        
        // Если это первое открытие, начинаем новую сессию
        if (!chatState.sessionId) {
            startChatSession();
        }
        
        // Фокус на поле ввода
        setTimeout(() => {
            document.getElementById('chat-input').focus();
        }, 100);
    } else {
        chatWindow.classList.remove('active');
        chatBubble.style.display = 'flex';
    }
}

// Открыть чат (для кнопок на лендинге)
function openChat() {
    if (!chatState.isOpen) {
        toggleChat();
    }
}

// Начать новую сессию чата
async function startChatSession() {
    try {
        const response = await fetch('/api/chat/start', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        if (!response.ok) {
            throw new Error('Failed to start chat session');
        }
        
        const data = await response.json();
        chatState.sessionId = data.session_id;
        
        // Добавляем приветственное сообщение
        addMessage(data.message, 'assistant');
        
    } catch (error) {
        console.error('Error starting chat:', error);
        addMessage('Извините, произошла ошибка. Попробуйте обновить страницу.', 'assistant');
    }
}

// Отправить сообщение
async function sendMessage() {
    const input = document.getElementById('chat-input');
    const message = input.value.trim();
    
    if (!message || chatState.isWaiting) {
        return;
    }
    
    if (!chatState.sessionId) {
        console.error('No active session');
        return;
    }
    
    // Добавляем сообщение пользователя
    addMessage(message, 'user');
    input.value = '';
    
    // Показываем индикатор печатания
    showTypingIndicator();
    chatState.isWaiting = true;
    
    try {
        const response = await fetch('/api/chat/message', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                session_id: chatState.sessionId,
                message: message
            })
        });
        
        if (!response.ok) {
            throw new Error('Failed to send message');
        }
        
        const data = await response.json();
        
        // Скрываем индикатор печатания
        hideTypingIndicator();
        
        // Добавляем ответ ассистента
        addMessage(data.message, 'assistant');
        
        // Если заявка завершена, можно показать дополнительное уведомление
        if (data.is_complete) {
            setTimeout(() => {
                addMessage('Чтобы начать новый диалог, закройте и откройте чат снова.', 'assistant');
            }, 1000);
        }
        
    } catch (error) {
        console.error('Error sending message:', error);
        hideTypingIndicator();
        addMessage('Извините, произошла ошибка. Попробуйте ещё раз.', 'assistant');
    } finally {
        chatState.isWaiting = false;
    }
}

// Добавить сообщение в чат
function addMessage(text, sender) {
    const messagesContainer = document.getElementById('chat-messages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `chat-message ${sender}`;
    messageDiv.textContent = text;
    
    messagesContainer.appendChild(messageDiv);
    
    // Прокрутка вниз
    scrollToBottom();
}

// Показать индикатор печатания
function showTypingIndicator() {
    const indicator = document.getElementById('typing-indicator');
    indicator.style.display = 'flex';
    scrollToBottom();
}

// Скрыть индикатор печатания
function hideTypingIndicator() {
    const indicator = document.getElementById('typing-indicator');
    indicator.style.display = 'none';
}

// Прокрутка к последнему сообщению
function scrollToBottom() {
    const messagesContainer = document.getElementById('chat-messages');
    setTimeout(() => {
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }, 100);
}

// Обработка нажатия Enter
function handleKeyPress(event) {
    if (event.key === 'Enter' && !event.shiftKey) {
        event.preventDefault();
        sendMessage();
    }
}

// Плавная прокрутка для навигации
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    });
});

