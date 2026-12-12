import asyncio
import os
import random
from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message

router = Router()


class TaskStates(StatesGroup):
    waiting_square = State()
    waiting_upper = State()
    waiting_name = State()


# 1. Handler, который принимает число и возвращает его в квадрате
@router.message(Command("square"))
async def cmd_square(message: Message, state: FSMContext) -> None:
    await state.set_state(TaskStates.waiting_square)
    await message.answer("Введи число, а я возведу его в квадрат:")


@router.message(TaskStates.waiting_square)
async def process_square(message: Message, state: FSMContext) -> None:
    try:
        num = float((message.text or "").strip().replace(",", "."))
    except ValueError:
        await message.answer("Это не число. Попробуй ещё раз:")
        return

    res = num ** 2
    fmt = lambda x: int(x) if x.is_integer() else x
    await message.answer(f"Число в квадрате: {fmt(res)}")
    await state.clear()


# 2. Handler, который принимает слово и возвращает его в верхнем регистре
@router.message(Command("upper"))
async def cmd_upper(message: Message, state: FSMContext) -> None:
    await state.set_state(TaskStates.waiting_upper)
    await message.answer("Введи имя или любое слово:")


@router.message(TaskStates.waiting_upper)
async def process_upper(message: Message, state: FSMContext) -> None:
    word = (message.text or "").strip()
    if not word:
        await message.answer("Отправь текстовое слово:")
        return

    await message.answer(word.upper())
    await state.clear()


# 3. Handler, который принимает имя и возвращает «Тебя зовут <имя>»
@router.message(Command("name"))
async def cmd_name(message: Message, state: FSMContext) -> None:
    await state.set_state(TaskStates.waiting_name)
    await message.answer("Введи своё имя:")


@router.message(TaskStates.waiting_name)
async def process_name(message: Message, state: FSMContext) -> None:
    name = (message.text or "").strip()
    if not name:
        await message.answer("Введи имя текстом:")
        return

    await message.answer(f"Тебя зовут {name}")
    await state.clear()


# 4. Handler для команды /удача (рандом от 1 до 12; 3, 9, 12 — Победитель)
@router.message(Command("удача"))
async def cmd_luck(message: Message, state: FSMContext) -> None:
    await state.clear()
    number = random.randint(1, 12)
    if number in (3, 9, 12):
        await message.answer(f"Выпало число {number}. Победитель")
    else:
        await message.answer(f"Выпало число {number}. Попытайся еще раз")


@router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(
        "Привет! Выбери задачу:\n"
        "/square — возвести число в квадрат\n"
        "/upper — перевести слово в верхний регистр\n"
        "/name — вывести «Тебя зовут <имя>»\n"
        "/удача — испытать удачу (число от 1 до 12)"
    )


@router.message(F.text)
async def fallback(message: Message) -> None:
    await message.answer("Нажми /start, чтобы посмотреть доступные команды.")


async def main() -> None:
    token = os.getenv("BOT_TOKEN", "ВАШ_ТОКЕН_БОТА")
    bot = Bot(token=token)
    dp = Dispatcher()
    dp.include_router(router)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
