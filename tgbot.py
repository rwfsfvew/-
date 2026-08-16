import telebot
from telebot import types


TOKEN = "8004395908:AAEwsz5uKbGcac7AX3YCaIjg_5JB6X3ncb4"
bot = telebot.TeleBot(TOKEN)


def get_main_keyboard():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    btn_about = types.KeyboardButton("👤 Обо мне")
    btn_goal = types.KeyboardButton("🎯 Моя цель")
    btn_cap = types.KeyboardButton("🚪 Как я попал в CAP Edu")
    btn_mentor = types.KeyboardButton("🧑‍🏫 Мой ментор")
    btn_way = types.KeyboardButton("📈 Путь А → Б")
    btn_hobby = types.KeyboardButton("🎮 Мои хобби")
    btn_works = types.KeyboardButton("⭐️ Лучшие работы")
    btn_github = types.KeyboardButton("🐙 GitHub")
    
    markup.add(btn_about, btn_goal, btn_cap, btn_mentor, btn_way, btn_hobby, btn_works, btn_github)
    return markup


@bot.message_handler(commands=['start'])
def start_message(message):
    welcome_text = (
        f"Привет, {message.from_user.first_name}! 👋\n"
        "Я бот-портфолио. Здесь ты можешь узнать всё обо мне, моих проектах и целях. "
        "Жми на кнопки ниже! 👇"
    )
    bot.send_message(message.chat.id, welcome_text, reply_markup=get_main_keyboard())


@bot.message_handler(content_types=['text'])
def handle_text(message):
    chat_id = message.chat.id
    
    if message.text == "👤 Обо мне":
        text = (
            "Привет! Меня зовут Аслан. Мне 14 лет. 😎\n"
            "Я начинающий Python-разработчик. Люблю кодить и создавать крутые штуки."
        )
        bot.send_message(chat_id, text)
        
    elif message.text == "🎯 Моя цель":
        text = "🎯 Моя цель: Стать профессиональным разработчиком и поступить в университет за границей, запустить свой крупный IT-проект и [добавь что-то свое, например: устроиться на стажировку]!"
        bot.send_message(chat_id, text, parse_mode="Markdown")
        
    elif message.text == "🚪 Как я попал в CAP Edu":
        text = "🚪 В CAP Education я пришел, когда только начинал интересоваться IT. Представители CAP Edu приехали в нашу школу и пригласили нас на форум, а затем — на свои курсы. Мой отец купил мне этот курс, и теперь я готовлюсь к осуществлению своей будущей мечты с лучшими наставниками!"
        bot.send_message(chat_id, text)
        
    elif message.text == "🧑‍🏫 Мой ментор":
        text = "🧑‍🏫 Моего ментора зовут Диана. Она помогает мне разбираться в сложных темах, ревьюит код и дает крутые советы!"
        bot.send_message(chat_id, text)
        
    elif message.text == "📈 Путь А → Б":
        text = (
            "📈 **Мой прогресс:**\n"
            "• Точка А: Не умел писать код, путался в циклах.\n"
            "• Точка Б: Спокойно пишу логику на Python! 🚀"
        )
        bot.send_message(chat_id, text, parse_mode="Markdown")
        
    elif message.text == "🎮 Мои хобби":
        text = "🎮 Помимо программирования, я увлекаюсь футболом и баскетболом."
        bot.send_message(chat_id, text)
        
    elif message.text == "⭐️ Лучшие работы":
        text = (
            "⭐️ **Мои лучшие проекты:**\n"
            "1. Игра на Pygame (Dino и Ping Pong)\n"
            "2. Моя первая проектная работа (Робот, который играет в игру «Камень, ножницы, бумага»)\n"
            "3. Этот телеграм-бот (бот-портфолио обо мне)."
        )
        bot.send_message(chat_id, text, parse_mode="Markdown")
        
    elif message.text == "🐙 GitHub":
        
        inline_markup = types.InlineKeyboardMarkup()
        github_button = types.InlineKeyboardButton(text="Открыть мой GitHub 🐙", url="https://github.com/AslanSyrlybai")
        inline_markup.add(github_button)
        
        bot.send_message(chat_id, "Жми на кнопку, чтобы посмотреть мой код:", reply_markup=inline_markup)
        
    else:
        bot.send_message(chat_id, "Пользуйся кнопками меню, чтобы узнать обо мне больше! 😉", reply_markup=get_main_keyboard())


if __name__ == '__main__':
    print("Бот успешно запущен и готов к работе!")
    bot.polling(none_stop=True)
    
