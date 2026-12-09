import asyncio
import logging
import os
from aiogram import Bot, Dispatcher
from dotenv import load_dotenv

from db.database import init_db
from handlers import faq_ai, lead_form, start
from services.ai_service import FaqAIService


async def main() -> None:
    logging.basicConfig(level=logging.INFO)
    load_dotenv()

    bot_token = os.getenv("BOT_TOKEN", "").strip()
    gemini_api_key = os.getenv("GEMINI_API_KEY", "").strip()
    db_path = os.getenv("DB_PATH", "data/bot.db").strip()
    faq_path = os.getenv("FAQ_PATH", "data/faq.json").strip()
    admin_raw = os.getenv("ADMIN_CHAT_ID", "").strip()
    admin_chat_id = int(admin_raw) if admin_raw.isdigit() else None

    if not bot_token or not gemini_api_key:
        raise RuntimeError("Не задано BOT_TOKEN або GEMINI_API_KEY у змінних середовища.")

    init_db(db_path)
    faq_service = FaqAIService(api_key=gemini_api_key, faq_path=faq_path)

    bot = Bot(token=bot_token)
    dp = Dispatcher()
    dp.include_router(start.router)
    dp.include_router(lead_form.router)
    dp.include_router(faq_ai.router)

    await dp.start_polling(
        bot,
        db_path=db_path,
        admin_chat_id=admin_chat_id,
        faq_service=faq_service,
    )


if __name__ == "__main__":
    asyncio.run(main())