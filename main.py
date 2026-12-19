import os
import asyncio
import logging
import sqlite3
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.utils.deep_linking import create_start_link, decode_payload

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHANNEL = os.getenv("CHANNEL_USERNAME", "@Free_Fire_aeikh")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))
DB_PATH = os.getenv("DB_PATH", "bot.db")

logging.basicConfig(level=logging.INFO)
dp = Dispatcher()

def db():
    con = sqlite3.connect(DB_PATH)
    con.execute("""CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY, username TEXT, points INTEGER DEFAULT 0,
        invited_by INTEGER, joined_channel INTEGER DEFAULT 0
    )""")
    con.commit()
    return con

def add_user(user_id, username, invited_by=None):
    con = db()
    existing = con.execute("SELECT user_id FROM users WHERE user_id=?", (user_id,)).fetchone()
    if not existing:
        if invited_by == user_id:
            invited_by = None
        con.execute("INSERT INTO users(user_id, username, invited_by) VALUES(?,?,?)",
                    (user_id, username or "", invited_by))
    else:
        con.execute("UPDATE users SET username=? WHERE user_id=?", (username or "", user_id))
    con.commit()
    con.close()

def get_user(user_id):
    con = db()
    row = con.execute("SELECT points, invited_by FROM users WHERE user_id=?", (user_id,)).fetchone()
    count = con.execute("SELECT COUNT(*) FROM users WHERE invited_by=?", (user_id,)).fetchone()[0]
    con.close()
    return row, count

def keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="💎 Mening almazlarim"), KeyboardButton(text="👥 Do‘st taklif qilish")],
            [KeyboardButton(text="📢 Kanal"), KeyboardButton(text="ℹ️ Yordam")]
        ],
        resize_keyboard=True
    )

async def is_subscribed(bot: Bot, user_id: int) -> bool:
    try:
        member = await bot.get_chat_member(CHANNEL, user_id)
        return member.status not in ("left", "kicked")
    except Exception:
        return False

@dp.message(CommandStart())
async def start(message: Message, bot: Bot):
    payload = ""
    parts = (message.text or "").split(maxsplit=1)
    if len(parts) > 1:
        try:
            payload = decode_payload(parts[1])
        except Exception:
            payload = parts[1]
    inviter = int(payload) if payload.isdigit() else None
    add_user(message.from_user.id, message.from_user.username, inviter)

    if not await is_subscribed(bot, message.from_user.id):
        await message.answer(
            f"Assalomu alaykum! Botdan foydalanish uchun avval kanalga obuna bo‘ling:\n{CHANNEL}\n\n"
            "Obuna bo‘lgach /start ni qayta yuboring.",
            reply_markup=keyboard()
        )
        return

    await message.answer(
        "Assalomu alaykum! 💎\nFredy Almaz botiga xush kelibsiz.\n\n"
        "Bu botdagi ballar demo hisoblanadi. Sovrin yoki almaz berilishi admin tomonidan alohida tekshiriladi.",
        reply_markup=keyboard()
    )

@dp.message(F.text == "💎 Mening almazlarim")
async def points(message: Message):
    row, invited = get_user(message.from_user.id)
    points = row[0] if row else 0
    await message.answer(f"💎 Hisobingiz: {points} ball\n👥 Takliflaringiz: {invited} ta")

@dp.message(F.text == "👥 Do‘st taklif qilish")
async def invite(message: Message, bot: Bot):
    link = await create_start_link(bot, str(message.from_user.id), encode=True)
    _, invited = get_user(message.from_user.id)
    await message.answer(
        f"Do‘stlaringizga shu havolani yuboring:\n{link}\n\n"
        f"Hisoblangan takliflar: {invited} ta.\nFaqat haqiqiy yangi foydalanuvchilar hisoblanadi."
    )

@dp.message(F.text == "📢 Kanal")
async def channel(message: Message):
    await message.answer(f"Rasmiy kanal: {CHANNEL}\nObuna bo‘lgach /start ni qayta yuboring.")

@dp.message(F.text == "ℹ️ Yordam")
async def help_message(message: Message):
    await message.answer("Yordam uchun bot administratoriga murojaat qiling.\n"
                         "Hech kimga Telegram tasdiqlash kodi yoki parolingizni bermang.")

@dp.message(Command("addpoints"))
async def add_points(message: Message):
    if not ADMIN_ID or message.from_user.id != ADMIN_ID:
        return
    args = (message.text or "").split()
    if len(args) != 3 or not args[1].isdigit() or not args[2].isdigit():
        await message.answer("Foydalanish: /addpoints USER_ID MIQDOR")
        return
    user_id, amount = int(args[1]), int(args[2])
    con = db()
    con.execute("UPDATE users SET points=points+? WHERE user_id=?", (amount, user_id))
    con.commit()
    con.close()
    await message.answer("Ball qo‘shish amali bajarildi.")

async def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN environment variable is missing")
    bot = Bot(BOT_TOKEN)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
