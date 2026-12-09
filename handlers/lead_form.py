from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message
from db.database import save_lead

router = Router()
MAX_FIELD_LEN = 1500


class LeadForm(StatesGroup):
    waiting_name = State()
    waiting_contact = State()
    waiting_description = State()
    confirming = State()


def confirm_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="Підтвердити", callback_data="lead:confirm"),
                InlineKeyboardButton(text="Скасувати", callback_data="lead:cancel"),
            ]
        ]
    )


@router.message(F.text == "Скасувати дію")
async def cancel_action(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("Поточну дію скасовано.")


@router.message(F.text == "Залишити заявку")
async def start_lead(message: Message, state: FSMContext) -> None:
    await state.clear()
    await state.set_state(LeadForm.waiting_name)
    await message.answer("Як до вас звертатися? (Ім'я або назва компанії)")


@router.message(LeadForm.waiting_name)
async def process_name(message: Message, state: FSMContext) -> None:
    text = (message.text or "").strip()
    if len(text) < 2 or len(text) > MAX_FIELD_LEN:
        await message.answer("Введіть коректне ім'я або назву (від 2 символів).")
        return
    await state.update_data(client_name=text)
    await state.set_state(LeadForm.waiting_contact)
    await message.answer("Вкажіть контакт для зв'язку (телефон, @username або email):")


@router.message(LeadForm.waiting_contact)
async def process_contact(message: Message, state: FSMContext) -> None:
    text = (message.text or "").strip()
    if len(text) < 4 or len(text) > MAX_FIELD_LEN:
        await message.answer("Вкажіть коректний контакт (мінімум 4 символи).")
        return
    await state.update_data(contact_info=text)
    await state.set_state(LeadForm.waiting_description)
    await message.answer("Коротко опишіть задачу (що потрібно автоматизувати або зробити):")


@router.message(LeadForm.waiting_description)
async def process_description(message: Message, state: FSMContext) -> None:
    text = (message.text or "").strip()
    if len(text) < 5 or len(text) > MAX_FIELD_LEN:
        await message.answer("Опишіть задачу трохи детальніше (від 5 символів).")
        return
    await state.update_data(task_description=text)
    data = await state.get_data()
    await state.set_state(LeadForm.confirming)

    preview = (
        "Перевірте заявку:\n"
        f"• Ім'я: {data['client_name']}\n"
        f"• Контакт: {data['contact_info']}\n"
        f"• Задача: {data['task_description']}"
    )
    await message.answer(preview, reply_markup=confirm_keyboard())


@router.callback_query(LeadForm.confirming, F.data == "lead:cancel")
async def cancel_lead(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.message.edit_text("Заявку скасовано.")
    await callback.answer()


@router.callback_query(LeadForm.confirming, F.data == "lead:confirm")
async def confirm_lead(
    callback: CallbackQuery,
    state: FSMContext,
    db_path: str,
    admin_chat_id: int | None,
) -> None:
    data = await state.get_data()
    user = callback.from_user

    if not data or not user:
        await state.clear()
        await callback.answer("Дані заявки застаріли, почніть заново.", show_alert=True)
        return

    lead_id = save_lead(
        db_path=db_path,
        tg_user_id=user.id,
        tg_username=user.username,
        client_name=data["client_name"],
        contact_info=data["contact_info"],
        task_description=data["task_description"],
    )
    await state.clear()
    await callback.message.edit_text(f"Заявку #{lead_id} збережено. Менеджер зв'яжеться з вами.")
    await callback.answer()

    if admin_chat_id:
        admin_text = (
            f"Нова заявка #{lead_id}\n"
            f"Клієнт: {data['client_name']} (@{user.username or 'немає'})\n"
            f"Контакт: {data['contact_info']}\n"
            f"Задача: {data['task_description']}"
        )
        try:
            await callback.bot.send_message(chat_id=admin_chat_id, text=admin_text)
        except Exception:
            # Не блокуємо відповідь клієнту, якщо сповіщення адміну не пройшло
            pass