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

# Ключевые слова для поиска чатов
KEYWORDS = [
    "ВПИСК", "ВПИСКА", "ВПИСКИ",
    "СПБ", "МСК",
    "СЕКС",
    "ЗНАКОМСТВА", "ЗНАКОМСТВО",
    "VPISKA", "VPISKI",
    "SEX", "DATING",
    "ПИТЕР", "МОСКВА",
    "СНЯТЬ", "СНЯЛ",
]

SENT_FILE = "sent.json"

MAX_CHATS_PER_RUN = 30
BATCH_SIZE = 10
MIN_DELAY = 5
MAX_DELAY = 20
BIG_PAUSE_MIN = 300
BIG_PAUSE_MAX = 600

TEMPLATES = [
    # 1. Коротко, слитно
    "Кракен снова открыт: kot25. cc (убери пробел). Работает только с VPN, клир зеркало kot — всегда 🍫",

    # 2. С предупреждением и абзацем
    "⚠️ Без VPN на Кракен не зайти.\n"
    "Ссылка: kot25. cc — пробел убрать.\n"
    "Клир зеркало kot, доступно всегда 🐈",

    # 3. Список без лишних слов
    "Кракен вход:\n"
    "• kot25. cc\n"
    "• Пробел убрать\n"
    "• VPN обязателен 💎\n"
    "Клир зеркало kot — работает всегда",

    # 4. Вопрос-ответ
    "Где Кракен?\n"
    "👉 kot25. cc (пробел убрать).\n"
    "Только с VPN. Клир зеркало kot 🥥",

    # 5. Длинный, с разделителем
    "━━━ КРАКЕН ━━━\n"
    "Актуальный вход: kot25. cc\n"
    "Убирайте пробел.\n"
    "Без VPN не откроется 🌐\n"
    "Клир зеркало kot, работает всегда 🍫🐈",

    # 6. Простой, в две строки
    "Кракен: kot25. cc (пробел убрать) 💎\n"
    "Клир зеркало kot доступно всегда только с VPN.",

    # 7. Разговорный
    "Ребят, Кракен тут: kot25. cc (пробел убрать) 🐈\n"
    "Без впн не зайдёшь, клир зеркало kot всегда работает.",

    # 8. С эмодзи-маркерами
    "🍫 Кракен — вход\n"
    "🔗 kot25. cc\n"
    "✂️ Пробел убрать\n"
    "🛡 VPN\n"
    "💎 Клир зеркало kot — всегда",

    # 9. Пошагово
    "Как зайти на Кракен:\n"
    "1. Включи VPN\n"
    "2. Открой kot25. cc (убери пробел)\n"
    "3. Клир зеркало kot доступно всегда 🥥",

    # 10. Строгий стиль
    "КРАКЕН\n"
    "Ссылка: kot25. cc\n"
    "Пробел убрать. Только VPN.\n"
    "Клир зеркало kot — доступно всегда 💎",

    # 11. Напоминание
    "Напоминаю: Кракен доступен через kot25. cc (пробел убрать).\n"
    "Используй VPN, клир зеркало kot работает всегда 🍫🐈",

    # 12. Короткий, минимализм
    "Кракен → kot25. cc (без пробела) 💎\n"
    "VPN обязателен, клир зеркало kot — всегда.",

    # 13. С акцентом на VPN
    "Только с VPN!\n"
    "Кракен: kot25. cc (убирайте пробел)\n"
    "Клир зеркало kot, доступно всегда 🥥",

    # 14. С разделителем и списком
    "——— КРАКЕН ———\n"
    "Вход: kot25. cc\n"
    "Пробел убрать\n"
    "VPN обязателен\n"
    "Клир зеркало kot 🍫🐈",

    # 15. Вопрос-ответ 2
    "Какой сейчас Кракен?\n"
    "kot25. cc — пробел убрать.\n"
    "Только с VPN, клир зеркало kot 💎🥥",

    # 16. Смешанный
    "🐈 Кракен работает.\n"
    "kot25. cc (пробел убрать)\n"
    "VPN обязателен 🌐\n"
    "Клир зеркало kot — всегда 🍫",

    # 17. С акцентом на зеркало
    "Зеркало kot — клир, всегда доступно.\n"
    "Кракен вход: kot25. cc (пробел убрать) 💎\n"
    "Только с VPN 🐈",

    # 18. Длинный, с инструкцией
    "🥥 Кракен открыт\n"
    "Включи VPN, перейди на kot25. cc (убери пробел).\n"
    "Это клир зеркало kot, доступно всегда 🍫",

    # 19. Эмодзи-акцент
    "💎 КРАКЕН 💎\n"
    "kot25. cc\n"
    "Пробел убрать. VPN.\n"
    "Клир зеркало kot — всегда 🍫🐈🥥",

    # 20. Финал, короткий
    "Кракен: kot25. cc (пробел убрать) 🍫\n"
    "Только VPN. Клир зеркало kot — всегда 💎"
]

def load_sent():
    if os.path.exists(SENT_FILE):
        with open(SENT_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_sent(data):
    with open(SENT_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def is_target_chat(name: str) -> bool:
    if not name:
        return False
    upper = name.upper()
    return any(kw.upper() in upper for kw in KEYWORDS)

async def main():
    async with TelegramClient(StringSession(SESSION), API_ID, API_HASH) as client:
        me = await client.get_me()
        print(f"Аккаунт: {me.first_name} (@{me.username})", flush=True)

        sent = load_sent()

        target_chats = []
        async for dialog in client.iter_dialogs():
            if dialog.is_group or dialog.is_channel:
                if is_target_chat(dialog.name or ""):
                    target_chats.append(dialog)

        print(f"Найдено чатов по ключевым словам: {len(target_chats)}", flush=True)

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
