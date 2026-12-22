import os
import asyncio
import random
from telethon.sync import TelegramClient
from telethon.sessions import StringSession
from telethon.errors import FloodWaitError, ChatWriteForbiddenError

API_ID = int(os.environ["TG_API_ID"])
API_HASH = os.environ["TG_API_HASH"]
SESSION = os.environ["TG_SESSION"]
TARGET_CHATS = [x.strip() for x in os.environ["TARGET_CHATS"].split(",") if x.strip()]

# Варианты сообщений — обязательно разные, чтобы не пахло спамом
MESSAGES = [
    "Привет! Напоминаю про обновление — загляни в канал.",
    "Всем привет 👋 Сегодня в 18:00 встреча, не пропустите.",
    "Небольшое напоминание: осталось 2 дня до дедлайна.",
]

async def main():
    async with TelegramClient(StringSession(SESSION), API_ID, API_HASH) as client:
        me = await client.get_me()
        print(f"Залогинен как: {me.first_name} (@{me.username})")

        for chat in TARGET_CHATS:
            try:
                # Проверяем, что чат существует и мы можем писать
                entity = await client.get_entity(chat)

                # Случайная задержка перед каждым сообщением (15–30 сек)
                delay = random.randint(15, 30)
                print(f"Ждём {delay} сек перед отправкой в {chat}...")
                await asyncio.sleep(delay)

                text = random.choice(MESSAGES)
                await client.send_message(entity, text)
                print(f"✅ Отправлено в {chat}")

            except FloodWaitError as e:
                print(f"⛔ FloodWait: ждём {e.seconds} сек")
                await asyncio.sleep(e.seconds)

            except ChatWriteForbiddenError:
                print(f"🚫 Нет прав писать в {chat}, пропускаем")

            except Exception as e:
                print(f"❌ Ошибка для {chat}: {e}")

if __name__ == "__main__":
    asyncio.run(main())
