import logging
import json
import requests
from aiogram import Bot, Dispatcher, types
import os

# --- Настройки ---
API_TOKEN = os.getenv("TELEGRAM_BOT_API_TOKEN")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

logging.basicConfig(level=logging.INFO)

bot = Bot(token=API_TOKEN)
dp = Dispatcher()
dp.bot = bot

# --- Загрузка данных study_plans.json ---
# чтобы масштабировать систему на большее количество учебных планов, стоит сохранять информацию в векторную БД и использовать для формирования ответов только релевантные чанки текста
with open("data/study_plans.json", "r", encoding="utf-8") as f:
    study_plans_data = json.load(f)

# --- Хранилище контекста для каждого пользователя ---
user_context = {}

# --- Обработчик сообщений ---
@dp.message_handler()
async def message_handler(message: types.Message):
    user_id = message.from_user.id
    text = message.text.strip()

    # Формируем системный промпт с данными из study_plans.json
    system_prompt = (
        """ 
        Ты — помощник абитуриента, помогающий разобраться какая из двух магистерских программ ему подходит и как наилучшим образом спланировать учёбу, исходя из учебных планов. В study_plans.json содержится информация о двух магистерских программах.
        В поле name -  название программы, в поле content - учебный план.
        """
        + json.dumps(study_plans_data, ensure_ascii=False, indent=2)
        + "\n\n"
        +
        """
        Анализируй запросы абитуриента и помогай ему выбрать программу, которая ему подходит, учитывая бэкграунд и интересы абитуриента.
        Отвечай только на релевантные вопросы по обучению в выбранных магистратурах. Если вопрос не релевантен, отвечай "Я не знаю".
        """
    )

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": text},
    ]

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }

    data = {
        "model": "gpt-4o-mini",
        "messages": messages,
        "max_tokens": 200,
    }

    try:
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers=headers,
            json=data,
            timeout=15
        )
        response.raise_for_status()
        result = response.json()
        reply_text = result["choices"][0]["message"]["content"].strip()
    except Exception as e:
        logging.error(f"Ошибка в OpenRouter API: {e}")
        reply_text = "Извини, не могу сейчас ответить. Попробуй позже."

    await message.reply(reply_text)

if __name__ == "__main__":
    dp.start_polling(skip_updates=True)
