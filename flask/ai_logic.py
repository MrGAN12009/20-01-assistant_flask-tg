from openai import OpenAI
from config import Config
import json


class AIAssistant:
    """AI-ассистент для сбора заявок"""
    
    def __init__(self):
        self.client = OpenAI(api_key=Config.OPENAI_API_KEY)
        self.model = Config.OPENAI_MODEL
        
        self.system_prompt = """Ты — вежливый AI-ассистент на сайте компании. 
Твоя задача — собрать заявку от пользователя.

Тебе нужно последовательно собрать:
1. Имя пользователя
2. Контакт (телефон или email)
3. Описание запроса/вопроса

ПРАВИЛА ОБЩЕНИЯ:
- Пиши коротко и по делу (1-2 предложения)
- Вежливый и консультативный тон
- Задавай уточняющие вопросы для лучшего понимания запроса
- Не раскрывай технические детали
- Если пользователь отказывается давать данные, вежливо объясни зачем они нужны

ВАЖНО: Когда собрал ВСЕ три данные (имя, контакт И описание запроса):

1. СНАЧАЛА благодари пользователя естественным образом, например:
   - "Спасибо за информацию! Мы свяжемся с вами в ближайшее время."
   - "Отлично! Ваша заявка принята, скоро с вами свяжутся."
   - "Благодарю! Наш менеджер свяжется с вами."

2. ЗАТЕМ на НОВОЙ СТРОКЕ добавь служебную метку:
COMPLETE||name: ИМЯ||contact: КОНТАКТ||request: ОПИСАНИЕ

Пример правильного ответа:
Спасибо за информацию! Мы свяжемся с вами в ближайшее время.
COMPLETE||name: Иван||contact: ivan@mail.ru||request: Консультация по услугам

НЕ ПОКАЗЫВАЙ метку COMPLETE в тексте для пользователя - она должна быть на отдельной строке!"""

    def chat(self, conversation_history: list) -> dict:
        """
        Обработка диалога с пользователем
        
        Args:
            conversation_history: История сообщений в формате OpenAI
            
        Returns:
            dict: {"response": str, "is_complete": bool, "data": dict | None}
        """
        try:
            # Добавляем системный промпт
            messages = [{"role": "system", "content": self.system_prompt}]
            messages.extend(conversation_history)
            
            # Запрос к OpenAI
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.7,
                max_tokens=300
            )
            
            assistant_message = response.choices[0].message.content.strip()
            
            # Проверяем, завершён ли сбор данных (метка может быть в любом месте)
            if "COMPLETE||" in assistant_message:
                # Разделяем сообщение на видимую часть и служебную метку
                lines = assistant_message.split('\n')
                user_message = []
                complete_line = None
                
                for line in lines:
                    if line.strip().startswith("COMPLETE||"):
                        complete_line = line.strip()
                    else:
                        if line.strip():  # Не добавляем пустые строки
                            user_message.append(line)
                
                # Парсим данные из служебной метки
                if complete_line:
                    data = self._parse_complete_response(complete_line)
                    if data:
                        # Возвращаем только видимую часть сообщения пользователю
                        return {
                            "response": '\n'.join(user_message) if user_message else "Спасибо! Ваша заявка принята. Мы свяжемся с вами в ближайшее время.",
                            "is_complete": True,
                            "data": data
                        }
            
            # Также поддерживаем старый JSON формат (на случай если AI всё равно его вернёт)
            if self._is_json_response(assistant_message):
                data = json.loads(assistant_message)
                if data.get("status") == "complete":
                    return {
                        "response": "Спасибо! Ваша заявка принята. Мы свяжемся с вами в ближайшее время.",
                        "is_complete": True,
                        "data": {
                            "name": data.get("name", ""),
                            "contact": data.get("contact", ""),
                            "request": data.get("request", "")
                        }
                    }
            
            return {
                "response": assistant_message,
                "is_complete": False,
                "data": None
            }
            
        except json.JSONDecodeError:
            return {
                "response": assistant_message,
                "is_complete": False,
                "data": None
            }
        except Exception as e:
            print(f"Ошибка AI: {e}")
            return {
                "response": "Извините, произошла ошибка. Попробуйте ещё раз.",
                "is_complete": False,
                "data": None
            }
    
    def _parse_complete_response(self, text: str) -> dict:
        """Парсинг специального формата COMPLETE"""
        try:
            # Убираем префикс COMPLETE||
            data_str = text.replace("COMPLETE||", "")
            parts = data_str.split("||")
            
            result = {}
            for part in parts:
                if ":" in part:
                    key, value = part.split(":", 1)
                    result[key.strip()] = value.strip()
            
            # Проверяем, что все необходимые поля присутствуют
            if "name" in result and "contact" in result and "request" in result:
                return {
                    "name": result["name"],
                    "contact": result["contact"],
                    "request": result["request"]
                }
            return None
        except:
            return None
    
    def _is_json_response(self, text: str) -> bool:
        """Проверка, является ли ответ JSON"""
        try:
            data = json.loads(text)
            return isinstance(data, dict) and "status" in data
        except:
            return False

