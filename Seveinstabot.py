import asyncio
import logging
import os
import uuid
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from yt_dlp import YoutubeDL

TOKEN = "8459392200:AAEfGEFL9C53ZcdgzWADaM95ZszKVtnPjPw"

logging.basicConfig(level=logging.INFO)
bot = Bot(token=TOKEN)
dp = Dispatcher()

DOWNLOAD_FOLDER = "downloads"
os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

def download_insta(url: str) -> str:
    unique_id = str(uuid.uuid4())  # уникальное имя файла
    ydl_opts = {
        'format': 'best',
        'outtmpl': f'{DOWNLOAD_FOLDER}/insta_{unique_id}.%(ext)s',
        'noplaylist': True,
        'quiet': True,
        'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }
    with YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        return ydl.prepare_filename(info)

@dp.message(Command("start"))
async def start(message: types.Message):
    await message.answer("👋 Привет! Скинь ссылку на Instagram (пост или Reels), и я пришлю медиа.")

@dp.message(F.text.startswith("https://www.instagram.com"))
async def handle_insta(message: types.Message):
    url = message.text.strip()
    status = await message.answer("⏳ Скачиваю... Подожди секунд 5-15.")

    loop = asyncio.get_running_loop()
    try:
        file_path = await loop.run_in_executor(None, download_insta, url)

        if not os.path.exists(file_path):
            await status.edit_text("❌ Ошибка: файл не создался")
            return

        file_size = os.path.getsize(file_path)
        if file_size > 50 * 1024 * 1024:  # проверка на размер >50 МБ
            await status.edit_text("⚠️ Файл слишком большой для отправки. Попробуй другой пост.")
            os.remove(file_path)
            return

        await status.edit_text("📤 Отправляю файл...")
        ext = os.path.splitext(file_path)[1].lower()
        media = types.FSInputFile(file_path)

        if ext in ['.mp4', '.mov', '.mkv']:
            await bot.send_video(message.chat.id, media)
        elif ext in ['.jpg', '.jpeg', '.png', '.webp']:
            await bot.send_photo(message.chat.id, media)
        else:
            await bot.send_document(message.chat.id, media)

        os.remove(file_path)
        await status.delete()

    except Exception as e:
        logging.exception(e)
        await status.edit_text(f"❌ Ошибка: не удалось скачать медиа.\n{e}")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
