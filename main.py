import telebot
import requests
import json
import os

TOKEN = "ТВОЙ_ТОКЕН_СЮДА"
bot = telebot.TeleBot(TOKEN)

SETTINGS_FILE = "settings.json"
def load_settings():
    if not os.path.exists(SETTINGS_FILE):
        return {}
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return {}

def save_settings(settings):
    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(settings, f, ensure_ascii=False, indent=4)
    except IOError as e:
        print(f"Ошибка сохранения настроек: {e}")

def get_random_fact():
    url = "https://uselessfacts.jsph.pl/api/v2/facts/random"
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        data = response.json()
        return data.get("text", "Не удалось получить факт.")
    except requests.exceptions.RequestException as e:
        return f"Ошибка при получении факта: {e}"

@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(
        message.chat.id,
        "Привет! Я бот с интересными фактами.\n"
        "Доступные команды:\n"
        "/fact — получить случайный факт\n"
        "/set_topic — выбрать тему\n"
        "/settings — посмотреть текущие настройки"
    )
@bot.message_handler(commands=['fact'])
def fact(message):
    fact_text = get_random_fact()
    bot.send_message(message.chat.id, fact_text)

@bot.message_handler(commands=['set_topic'])
def save_topic(message):
    topic = message.text.strip()
    if not topic:
        bot.send_message(message.chat.id, "Тема не может быть пустой. Попробуй ещё раз: /set_topic")
        return
    settings = load_settings()
    chat_id = str(message.chat.id)
    settings[chat_id] = {"topic": topic.lower()}
    save_settings(settings)
    bot.send_message(message.chat.id, f"Тема сохранена: {topic}")

def save_topic(message):
    settings = load_settings()
    chat_id = str(message.chat.id)
    settings[chat_id] = {"topic": message.text}
    save_settings(settings)
    bot.send_message(message.chat.id, "Тема сохранена!")

@bot.message_handler(commands=['settings'])
def show_settings(message):
    settings = load_settings()
    chat_id = str(message.chat.id)
    user_settings = settings.get(chat_id, {})
    topic = user_settings.get("topic", "не выбрана")
    bot.send_message(message.chat.id, f"Текущая тема: {topic}")

@bot.message_handler(func=lambda message: True)
def echo(message):
    bot.send_message(message.chat.id, "Я не понимаю. Используй /fact для факта или /set_topic для выбора темы.")
if __name__ == "__main__":
    print("Бот запущен...")
    bot.infinity_polling()