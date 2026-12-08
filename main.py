import asyncio
import os
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from openai import AsyncOpenAI

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
AI_KEY = os.getenv("AI_KEY")

# Клиент ИИ (Groq совместим с OpenAI API)
ai = AsyncOpenAI(
    api_key=AI_KEY,
    base_url="https://api.groq.com/openai/v1"
)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Храним историю диалога по каждому пользователю
history = {}

@dp.message(Command("start"))
async def start(message: types.Message):
    await message.answer("Привет! Я ИИ-бот. Спроси меня о чем угодно 🤖")

@dp.message(Command("reset"))
async def reset(message: types.Message):
    history[message.from_user.id] = []
    await message.answer("История очищена ✅")

@dp.message()
async def chat(message: types.Message):
    user_id = message.from_user.id
    history.setdefault(user_id, [])

    # Добавляем сообщение пользователя в историю
    history[user_id].append({"role": "user", "content": message.text})

    # Ограничиваем историю последними 20 сообщениями
    history[user_id] = history[user_id][-20:]

    await bot.send_chat_action(message.chat.id, "typing")

    try:
        response = await ai.chat.completions.create(
            model="llama-3.3-70b-versatile",  # бесплатная модель Groq
            messages=[
                {"role": "system", "content": "Ты дружелюбный помощник. Отвечай кратко и по делу."},
                *history[user_id]
            ]
        )
        answer = response.choices[0].message.content
        history[user_id].append({"role": "assistant", "content": answer})
        await message.answer(answer)
    except Exception as e:
        await message.answer(f"Ошибка: {e}")

async def main():
    print("Бот запущен...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
