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

MAX_CHATS_PER_RUN = 30         # максимум 30 чатов за запуск (3 блока по 10)
BATCH_SIZE = 10                # по 10 чатов в блоке
MIN_DELAY = 5                  # 5 секунд между чатами
MAX_DELAY = 20                 # 20 секунд между чатами
BIG_PAUSE_MIN = 300            # 5 минут между блоками
BIG_PAUSE_MAX = 600            # 10 минут между блоками

# 15 разных вариантов по структуре и стилю
TEMPLATES = [
    # 1. Классика с заголовком
    "КРАКЕН — ВХОД\n\nИспользуй VPN. Ссылка:\nkot25. cc (убирайте пробел)\n\nКлир зеркало kot. Доступно всегда только с VPN.",

    # 2. Коротко и по делу
    "Вход на кракен: kot25. cc — пробел убрать.\nТолько с впн. Клир зеркало kot всегда доступно.",

    # 3. С предупреждением
    "⚠️ Внимание: без VPN кракен не откроется.\nСсылка: kot25. cc (пробел убрать)\nКлир зеркало kot. Работает всегда с VPN.",

    # 4. Список
    "Актуальный вход на кракен:\n• Ссылка: kot25. cc\n• Пробел убрать\n• Обязательно VPN\n• Клир зеркало kot доступно всегда",

    # 5. С эмодзи
    "🔗 Вход на кракен\nkot25. cc (убирайте пробел)\n🌐 Только с VPN\n✅ Клир зеркало kot — доступно всегда",

    # 6. Вопрос-ответ
    "Как зайти на кракен?\n1) Включи VPN\n2) Открой kot25. cc (пробел убрать)\n3) Это клир зеркало kot, доступно всегда только с VPN.",

    # 7. С акцентом на зеркало
    "Зеркало kot — клир, работает всегда.\nВход: kot25. cc (пробел убрать)\nТолько с VPN. Кракен доступен.",

    # 8. Минимализм
    "Кракен: kot25. cc (без пробела)\nVPN обязателен. Клир зеркало kot — всегда.",

    # 9. Пошагово
    "1. Включи VPN\n2. Перейди на kot25. cc (убери пробел)\n3. Вход на кракен открыт\nКлир зеркало kot доступно всегда только с VPN.",

    # 10. Строгий стиль
    "ВХОД НА КРАКЕН\nСсылка: kot25. cc\nПробел убрать. Только VPN.\nКлир зеркало kot — доступно всегда.",

    # 11. Разговорный
    "Ребят, вход на кракен тут: kot25. cc (пробел убрать).\nБез впн не зайдёшь. Клир зеркало kot всегда работает.",

    # 12. С разделителем
    "——— КРАКЕН ———\nВход: kot25. cc\nПробел убрать\nVPN обязателен\nКлир зеркало kot доступно всегда",

    # 13. С акцентом на VPN
    "Только с VPN!\nВход на кракен: kot25. cc (убирайте пробел)\nКлир зеркало kot. Доступно всегда.",

    # 14. В две строки
    "kot25. cc — убирайте пробел, это вход на кракен.\nКлир зеркало kot доступно всегда только с VPN.",

    # 15. Финал-напоминание
    "Напоминаю: кракен доступен через kot25. cc (пробел убрать).\nИспользуй VPN. Клир зеркало kot работает всегда."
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

        # Сначала те, куда давно не отправляли
        target_chats.sort(key=lambda d: sent.get(str(d.id), 0))
        target_chats = target_chats[:MAX_CHATS_PER_RUN]
        random.shuffle(target_chats)

        for i, chat in enumerate(target_chats):
            try:
                # Большая пауза каждые 10 чатов, кроме первого
                if i > 0 and i % BATCH_SIZE == 0:
                    big_pause = random.randint(BIG_PAUSE_MIN, BIG_PAUSE_MAX)
                    print(f"⏸ Большая пауза {big_pause} сек (после {i} чатов)...", flush=True)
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
