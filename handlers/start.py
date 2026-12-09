from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import KeyboardButton, Message, ReplyKeyboardMarkup

router = Router()

MAIN_MENU = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Залишити заявку"), KeyboardButton(text="Запитання по FAQ")],
        [KeyboardButton(text="Скасувати дію")],
    ],
    resize_keyboard=True,
)


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(
        "Привіт! Я допоможу оформити заявку або відповім на типові запитання за базою FAQ.",
        reply_markup=MAIN_MENU,
    )