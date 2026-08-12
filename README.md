# Echo AI — Telegram Chatbot

A smart Telegram chatbot powered by Google Gemini. It chats naturally, keeps conversation context, and answers in the same language you write in.

**Try it live:** [@EchoAIBOTS_bot](https://t.me/EchoAIBOTS_bot)

## Features

- Natural conversation with AI (Google Gemini 3.5 Flash Lite)
- Remembers the last 12 messages of the conversation
- Replies in the language of the user (English by default)
- Commands: `/start`, `/help`, `/clear`, `/id`, `/stats`

## Commands

| Command  | Description                              |
|----------|------------------------------------------|
| `/start` | Start the bot                            |
| `/help`  | Show list of commands                    |
| `/clear` | Reset conversation memory                |
| `/id`    | Show your Telegram user ID               |
| `/stats` | Count of messages you've sent            |

## How it works

1. User sends a message to the bot
2. Bot forwards the conversation to the Gemini API
3. Gemini generates a reply, bot sends it back
4. Context is kept per-user (last 12 messages)

## Tech stack

- Python 3.12
- aiogram 3 (Telegram Bot API)
- Google Gemini API
- httpx

## Setup

1. Clone the repo
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Create a `.env` file:

```
BOT_TOKEN=your_telegram_bot_token
GEMINI_API_KEY=your_gemini_api_key
# optional, needed if api.telegram.org is blocked in your region:
# PROXY_URL=http://127.0.0.1:2080
```

4. Run:

```bash
python main.py
```

## How to get keys

- **Bot token**: talk to [@BotFather](https://t.me/BotFather) in Telegram → `/newbot`
- **Gemini API key**: https://aistudio.google.com/app/apikey

## License

MIT
