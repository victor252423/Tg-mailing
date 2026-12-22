import os
import asyncio
import random
import json
from datetime import datetime
from telethon.sync import TelegramClient
from telethon.sessions import StringSession
from telethon.errors import FloodWaitError, ChatWriteForbiddenError

API_ID = int(os.environ["TG_API_ID"])
API_HASH = os.environ["TG_API_HASH"]
SESSION = os.environ["TG_SESSION"]

KEYWORD = "ВПИСКИ"
SENT_FILE = "sent.json"

MAX_CHATS_PER_RUN = 30
BATCH_SIZE = 10
MIN_DELAY = 5
MAX_DELAY = 20
BIG_PAUSE_MIN = 300
BIG_PAUSE_MAX = 600

TEMPLATES = [
    # 1
    "🔥 КРАКЕН — АКТУАЛЬНЫЙ ВХОД 🔥\n\n"
    "🔗 Ссылка: kot25. cc\n"
    "🚫 Убирайте пробел в ссылке\n"
    "🌐 Только с VPN\n"
    "💎 Клир зеркало kot\n"
    "🍫 Доступно всегда\n\n"
    "Заходи, пока работает!",

    # 2
    "🍫 Вход на Кракен\n"
    "━━━━━━━━━━━━━━\n"
    "📌 kot25. cc\n"
    "✂️ Пробел убрать\n"
    "🛡 Только через VPN\n"
    "💎 Клир зеркало kot\n"
    "♻️ Работает всегда",

    # 3
    "🐈 Нашёл рабочий вход?\n\n"
    "Вот он:\n"
    "👉 kot25. cc\n"
    "⚠️ Пробел убрать\n"
    "🔒 VPN обязателен\n"
    "💎 Клир зеркало kot — доступно всегда",

    # 4
    "💎 ЗЕРКАЛО KOT\n"
    "────────────\n"
    "Вход: kot25. cc\n"
    "Убирайте пробел\n"
    "VPN обязателен 🌐\n"
    "Клир, работает всегда 🍫",

    # 5
    "🥥 Кракен доступен\n\n"
    "🔗 kot25. cc (пробел убрать)\n"
    "🌐 Только с VPN\n"
    "✅ Клир зеркало kot\n"
    "⏳ Доступно всегда\n"
    "🐈 Заходи сейчас",

    # 6
    "⚠️ Внимание!\n"
    "Без VPN Кракен не откроется.\n\n"
    "🔗 Ссылка: kot25. cc\n"
    "✂️ Пробел убрать\n"
    "💎 Клир зеркало kot\n"
    "🍫 Доступно всегда только с VPN",

    # 7
    "🍫→🐈→💎→🥥\n\n"
    "Кракен вход:\n"
    "kot25. cc\n"
    "Пробел убрать\n"
    "VPN обязателен\n"
    "Клир зеркало kot — всегда",

    # 8
    "📌 Актуальная ссылка\n"
    "━━━━━━━━━━━━━━\n"
    "kot25. cc\n"
    "✂️ Убирайте пробел\n"
    "🌐 Только с VPN\n"
    "💎 Клир зеркало kot\n"
    "♻️ Доступно всегда",

    # 9
    "🐈 Кракен тут:\n\n"
    "1️⃣ Включи VPN\n"
    "2️⃣ Открой kot25. cc\n"
    "3️⃣ Убери пробел\n"
    "4️⃣ Клир зеркало kot\n"
    "5️⃣ Заходи 💎",

    # 10
    "🥥 Только с VPN!\n\n"
    "Вход на Кракен:\n"
    "👉 kot25. cc\n"
    "✂️ Пробел убрать\n"
    "💎 Клир зеркало kot\n"
    "🍫 Доступно всегда",

    # 11
    "💎 KOT — КЛИР ЗЕРКАЛО 💎\n\n"
    "Вход: kot25. cc\n"
    "Пробел убрать\n"
    "VPN обязателен 🌐\n"
    "Работает всегда 🍫🐈",

    # 12
    "🍫 Напоминание\n\n"
    "Кракен доступен через:\n"
    "kot25. cc\n"
    "✂️ Пробел убрать\n"
    "🌐 Используй VPN\n"
    "💎 Клир зеркало kot — всегда",

    # 13
    "🐈 Вход на Кракен\n"
    "────────────\n"
    "🔗 kot25. cc\n"
    "✂️ Убирайте пробел\n"
    "🛡 VPN обязателен\n"
    "💎 Клир зеркало kot\n"
    "🥥 Доступно всегда",

    # 14
    "🥥 Где Кракен?\n\n"
    "Здесь:\n"
    "🔗 kot25. cc\n"
    "Убирайте пробел\n"
    "Только с VPN 🌐\n"
    "Клир зеркало kot 💎\n"
    "🍫 Работает всегда",

    # 15
    "💎 ВХОД НА КРАКЕН 💎\n\n"
    "Ссылка: kot25. cc\n"
    "Пробел убрать\n"
    "Только VPN 🌐\n"
    "Клир зеркало kot 🍫\n"
    "Доступно всегда 🐈🥥",

    # 16
    "🍫 Коротко и по делу:\n\n"
    "Кракен → kot25. cc\n"
    "Пробел убрать\n"
    "VPN обязателен\n"
    "Клир зеркало kot\n"
    "Всегда доступно 💎",

    # 17
    "🐈 Держи рабочий вход:\n\n"
    "kot25. cc\n"
    "✂️ Пробел убрать\n"
    "🌐 Только с VPN\n"
    "💎 Клир зеркало kot\n"
    "🍫 Доступно всегда\n"
    "🥥 Не забудь VPN!",

    # 18
    "🥥 КРАКЕН ОТКРЫТ 🥥\n\n"
    "🔗 kot25. cc\n"
    "Убирайте пробел\n"
    "VPN обязателен 🌐\n"
    "Клир зеркало kot 💎\n"
    "🍫 Работает всегда",

    # 19
    "💎 Зеркало kot\n"
    "━━━━━━━━━━━━━━\n"
    "Вход: kot25. cc\n"
    "Пробел убрать\n"
    "Только VPN 🛡\n"
    "Клир, всегда доступно 🍫🐈",

    # 20
    "🍫🐈💎🥥\n\n"
    "Кракен вход:\n"
    "kot25. cc\n"
    "✂️ Пробел убрать\n"
    "🌐 VPN обязателен\n"
    "Клир зеркало kot\n"
    "Доступно всегда"
]

def load_sent():
    if os.path.exists(SENT_FILE):
        with open(SENT_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_sent(data):
    with open(SENT_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

async def main():
    async with TelegramClient(StringSession(SESSION), API_ID, API_HASH) as client:
        me = await client.get_me()
        print(f"Аккаунт: {me.first_name} (@{me.username})", flush=True)

        sent = load_sent()

        target_chats = []
        async for dialog in client.iter_dialogs():
            if dialog.is_group or dialog.is_channel:
                if KEYWORD in (dialog.name or "").upper():
                    target_chats.append(dialog)

        print(f"Найдено чатов с '{KEYWORD}': {len(target_chats)}", flush=True)

        target_chats.sort(key=lambda d: sent.get(str(d.id), 0))
        target_chats = target_chats[:MAX_CHATS_PER_RUN]
        random.shuffle(target_chats)

        for i, chat in enumerate(target_chats):
            try:
                if i > 0 and i % BATCH_SIZE == 0:
                    big_pause = random.randint(BIG_PAUSE_MIN, BIG_PAUSE_MAX)
                    print(f"⏸ Большая пауза {big_pause} сек...", flush=True)
                    await asyncio.sleep(big_pause)

                delay = random.randint(MIN_DELAY, MAX_DELAY)
                print(f"Пауза {delay} сек перед {chat.name}...", flush=True)
                await asyncio.sleep(delay)

                text = random.choice(TEMPLATES)
                await client.send_message(chat.id, text)
                sent[str(chat.id)] = int(datetime.now().timestamp())
                save_sent(sent)
                print(f"✅ Отправлено в {chat.name} в {datetime.now().strftime('%H:%M:%S')}", flush=True)

            except FloodWaitError as e:
                print(f"⛔ FloodWait {e.seconds} сек — ждём", flush=True)
                await asyncio.sleep(e.seconds + 60)

            except ChatWriteForbiddenError:
                print(f"🚫 Нет прав писать в {chat.name}", flush=True)

            except Exception as e:
                print(f"❌ Ошибка в {chat.name}: {e}", flush=True)

if __name__ == "__main__":
    asyncio.run(main())
