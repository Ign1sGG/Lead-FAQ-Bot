from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message
from services.ai_service import FaqAIService
import logging
from aiogram import F, Router
# ... решта імпортів без змін ...

logger = logging.getLogger(__name__)

router = Router()
MAX_QUESTION_LEN = 2000


class FaqStates(StatesGroup):
    waiting_question = State()


@router.message(F.text == "Запитання по FAQ")
async def start_faq(message: Message, state: FSMContext) -> None:
    await state.clear()
    await state.set_state(FaqStates.waiting_question)
    await message.answer("Напишіть ваше запитання — я перевірю його за базою FAQ.")


@router.message(FaqStates.waiting_question)
async def handle_faq_question(message: Message, faq_service: FaqAIService) -> None:
    question = (message.text or "").strip()
    if not question:
        await message.answer("Надішліть запитання текстом.")
        return
    if len(question) > MAX_QUESTION_LEN:
        await message.answer(f"Запитання занадто довге (ліміт {MAX_QUESTION_LEN} символів).")
        return

    try:
        reply = await faq_service.answer_question(question)
    except Exception:
        reply = (
            "Сервіс відповідей тимчасово недоступний. "
            "Ви можете натиснути «Залишити заявку», щоб зв'язатися напряму."
        )
    try:
        reply = await faq_service.answer_question(question)
    except Exception:
        logger.exception("Помилка під час звернення до FaqAIService")
        reply = (
            "Сервіс відповідей тимчасово недоступний. "
            "Ви можете натиснути «Залишити заявку», щоб зв'язатися напряму."
        )

    await message.answer(reply[:4000])