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

# Сколько чатов обрабатывать за один запуск (чтобы не словить FloodWait)
MAX_CHATS_PER_RUN = 8

# Паузы между чатами: от 5 до 15 минут
MIN_DELAY = 300
MAX_DELAY = 900

# 30 вариантов твоего текста, смысл сохранён, kot25. cc с пробелом
TEMPLATES = [
    "Вход и актуальная ссылка на кракен — используйте впн.\nkot25. cc - убирайте пробел, КЛИР ЗЕРКАЛО kot ДОСТУПНО ВСЕГДА ТОЛЬКО С VPN.",
    "Актуальный вход на кракен: kot25. cc (пробел убрать). Используйте впн — клир зеркало kot доступно всегда только с VPN.",
    "Ссылка на кракен: kot25. cc. Пробел убирайте. Вход только через впн. Клир зеркало kot работает всегда.",
    "Для входа на кракен используйте kot25. cc (убирайте пробел). Нужен впн. Это клир зеркало kot, доступно всегда только с VPN.",
    "Вход на кракен: kot25. cc — пробел убрать. Обязательно впн. Клир зеркало kot доступно всегда.",
    "Кракен вход: kot25. cc (без пробела). Только с впн. Клир зеркало kot работает всегда.",
    "Актуальная ссылка: kot25. cc — убирайте пробел. Используйте впн. Клир зеркало kot доступно всегда только с впн.",
    "Вход: kot25. cc (пробел убрать). Кракен. Только с впн. Клир зеркало kot — всегда доступно.",
    "Ссылка на вход: kot25. cc. Убирайте пробел. Кракен. Используйте впн. Клир зеркало kot всегда работает.",
    "Кракен: kot25. cc — без пробела. Вход только с впн. Клир зеркало kot доступно всегда.",
    "Вход и ссылка на кракен: kot25. cc (пробел убрать). Впн обязателен. Клир зеркало kot доступно всегда.",
    "Актуальный вход: kot25. cc. Пробел убрать. Кракен. Только впн. Клир зеркало kot всегда доступно.",
    "Кракен доступен: kot25. cc — убирайте пробел. Используйте впн. Клир зеркало kot работает всегда.",
    "Вход на кракен через kot25. cc (без пробела). Только с впн. Клир зеркало kot доступно всегда.",
    "Ссылка: kot25. cc. Убирай пробел. Вход на кракен. Впн обязателен. Клир зеркало kot — всегда.",
    "Актуальная ссылка на кракен: kot25. cc — пробел убрать. Впн. Клир зеркало kot доступно всегда только с впн.",
    "Вход: kot25. cc (убирайте пробел). Кракен. Используйте впн. Клир зеркало kot доступно всегда.",
    "Кракен вход: kot25. cc. Пробел убрать. Только впн. Клир зеркало kot работает всегда.",
    "Ссылка для входа: kot25. cc — без пробела. Кракен. Только с впн. Клир зеркало kot всегда доступно.",
    "Вход на кракен: kot25. cc (пробел убрать). Нужен впн. Клир зеркало kot доступно всегда только с впн.",
    "Актуальный вход на кракен — kot25. cc. Убирайте пробел. Используйте впн. Клир зеркало kot доступно всегда.",
    "Кракен: kot25. cc — пробел убрать. Вход только с впн. Клир зеркало kot работает всегда.",
    "Вход и ссылка: kot25. cc (без пробела). Кракен. Только впн. Клир зеркало kot доступно всегда.",
    "Ссылка на кракен: kot25. cc. Пробел убрать. Впн обязателен. Клир зеркало kot — всегда доступно.",
    "Актуальная ссылка: kot25. cc — убирайте пробел. Вход на кракен только с впн. Клир зеркало kot всегда работает.",
    "Вход на кракен: kot25. cc. Пробел убрать. Используйте впн. Клир зеркало kot доступно всегда только с впн.",
    "Кракен вход: kot25. cc (убирайте пробел). Впн обязателен. Клир зеркало kot всегда доступно.",
    "Ссылка: kot25. cc — без пробела. Кракен. Только впн. Клир зеркало kot работает всегда.",
    "Вход на кракен через kot25. cc. Пробел убрать. Только с впн. Клир зеркало kot доступно всегда.",
    "Актуальный вход: kot25. cc (пробел убрать). Кракен. Используйте впн. Клир зеркало kot доступно всегда только с впн."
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
        print(f"Аккаунт: {me.first_name} (@{me.username})")

        sent = load_sent()

        target_chats = []
        async for dialog in client.iter_dialogs():
            if dialog.is_group or dialog.is_channel:
                if KEYWORD in (dialog.name or "").upper():
                    target_chats.append(dialog)

        print(f"Найдено чатов с '{KEYWORD}': {len(target_chats)}")

        # Сначала те, куда давно не отправляли
        target_chats.sort(key=lambda d: sent.get(str(d.id), 0))
        target_chats = target_chats[:MAX_CHATS_PER_RUN]
        random.shuffle(target_chats)

        for chat in target_chats:
            try:
                delay = random.randint(MIN_DELAY, MAX_DELAY)
                print(f"Пауза {delay} сек перед {chat.name}...")
                await asyncio.sleep(delay)

                text = random.choice(TEMPLATES)
                await client.send_message(chat.id, text)
                sent[str(chat.id)] = int(datetime.now().timestamp())
                save_sent(sent)
                print(f"✅ Отправлено в {chat.name} в {datetime.now().strftime('%H:%M:%S')}")

            except FloodWaitError as e:
                print(f"⛔ FloodWait {e.seconds} сек — ждём")
                await asyncio.sleep(e.seconds + 60)

            except ChatWriteForbiddenError:
                print(f"🚫 Нет прав писать в {chat.name}")

            except Exception as e:
                print(f"❌ Ошибка в {chat.name}: {e}")

if __name__ == "__main__":
    asyncio.run(main())
