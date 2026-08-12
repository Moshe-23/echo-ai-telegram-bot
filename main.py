import asyncio
import os

import httpx
from aiogram import Bot, Dispatcher
from aiogram.filters import Command, CommandStart
from aiogram.types import Message
from dotenv import load_dotenv

import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    handlers=[
        logging.FileHandler("bot.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
log = logging.getLogger("bot")

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"

SYSTEM_PROMPT = (
    "You are Echo, a friendly and smart assistant bot. Never mention that you are "
    "Gemini, Google or any other AI — just answer as your own bot. Always reply in "
    "the same language the user writes in (English by default). Give complete, "
    "helpful answers without unnecessary fluff."
)

if not BOT_TOKEN:
    raise SystemExit("BOT_TOKEN is missing. Check .env")
if not GEMINI_API_KEY:
    raise SystemExit("GEMINI_API_KEY is missing. Check .env")

PROXY = os.getenv("PROXY_URL", "")

from aiogram.client.session.aiohttp import AiohttpSession

if PROXY:
    bot = Bot(token=BOT_TOKEN, session=AiohttpSession(proxy=PROXY))
else:
    bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

history: dict[int, list[dict]] = {}
msg_count: dict[int, int] = {}


async def ask_gemini(conversation: list[dict]) -> str:
    proxy = os.getenv("PROXY_URL", "")
    async with httpx.AsyncClient(timeout=60, proxy=proxy or None) as client:
        resp = await client.post(
            f"{GEMINI_URL}?key={GEMINI_API_KEY}",
            json={
                "system_instruction": {"parts": [{"text": SYSTEM_PROMPT}]},
                "contents": conversation,
                "generationConfig": {"maxOutputTokens": 2000, "temperature": 0.9},
            },
        )
        resp.raise_for_status()
        data = resp.json()
        try:
            return data["candidates"][0]["content"]["parts"][0]["text"]
        except (KeyError, IndexError):
            return "Sorry, I could not understand the AI response."


@dp.message(CommandStart())
async def start(message: Message):
    log.info("START from %s (%s)", message.from_user.username, message.from_user.id)
    await message.answer(
        "Hi! I'm Echo, your AI assistant. Just type a message, or send /help to see commands."
    )


@dp.message(Command("help"))
async def help_cmd(message: Message):
    await message.answer(
        "Commands:\n"
        "/start — start the bot\n"
        "/help — show this list\n"
        "/clear — reset the conversation memory\n"
        "/id — show your Telegram user ID\n"
        "/stats — how many messages you sent\n\n"
        "Otherwise, just write me anything and I'll answer."
    )


@dp.message(Command("clear"))
async def clear_cmd(message: Message):
    user_id = message.from_user.id
    history.pop(user_id, None)
    await message.answer("Memory cleared. Let's start fresh — ask me anything!")


@dp.message(Command("id"))
async def id_cmd(message: Message):
    await message.answer(f"Your Telegram user ID is: `{message.from_user.id}`")


@dp.message(Command("stats"))
async def stats_cmd(message: Message):
    user_id = message.from_user.id
    count = msg_count.get(user_id, 0)
    await message.answer(f"You have sent me {count} message(s) in this session.")


@dp.message()
async def chat(message: Message):
    user_id = message.from_user.id
    text = (message.text or "").strip()
    if not text:
        return

    msg_count[user_id] = msg_count.get(user_id, 0) + 1
    log.info("MSG from %s: %s", user_id, text[:100])

    conv = history.setdefault(user_id, [])
    conv.append({"role": "user", "parts": [{"text": text}]})
    conv = conv[-12:]

    try:
        answer = await ask_gemini(conv)
    except httpx.HTTPStatusError as e:
        answer = f"API error: {e.response.status_code}"
    except httpx.HTTPError:
        answer = "Network error, please try again."
    except Exception as e:
        log.exception("Unexpected error")
        answer = f"Internal error: {e}"

    conv.append({"role": "model", "parts": [{"text": answer}]})
    history[user_id] = conv

    await message.answer(answer)
    log.info("REPLY to %s: %s", user_id, answer[:100])


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
