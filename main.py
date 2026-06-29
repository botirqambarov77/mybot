import asyncio
import logging
import sys
from os import getenv

from aiogram import Bot, Dispatcher, Router, F, html
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton

# =====================================================================
# 1. SOZLAMALAR VA BOTNI INIZIALIZATSIYA QILISH
# =====================================================================
# Serverda .env fayl yaratib ichiga BOT_TOKEN=... deb yozasiz.
# Agarda test uchun tezda ishlatmoqchi bo'lsangiz, getenv("BOT_TOKEN") o'rniga 
# to'g'ridan-to'g'ri "TOKEN_BU_YERGA" yozishingiz ham mumkin (tavsiya etilmaydi).
BOT_TOKEN = "8839482391:AAGAUTc8L90gGL3F62Sd3WOQ9evS2zDVsXU"

if not BOT_TOKEN:
    logging.error("BOT_TOKEN topilmadi! .env faylni tekshiring yoki muhit o'zgaruvchisini sozlang.")
    sys.exit(1)

# Routerlarni yaratish
start_router = Router()
echo_router = Router()

# =====================================================================
# 2. KEYBOARDS (TUGMALAR)
# =====================================================================
def get_main_keyboard() -> ReplyKeyboardMarkup:
    kb = [
        [KeyboardButton(text="🚀 Loyiha Haqida"), KeyboardButton(text="📞 Aloqa")]
    ]
    return ReplyKeyboardMarkup(
        keyboard=kb,
        resize_keyboard=True,
        input_field_placeholder="Menudan birini tanlang..."
    )

# =====================================================================
# 3. HANDLERS (BUYRUQLAR VA XABARLARNI QAYTA ISHLASH)
# =====================================================================

# --- Start va Help Router ---
@start_router.message(CommandStart())
async def command_start_handler(message: Message) -> None:
    await message.answer(
        f"Salom, {html.bold(message.from_user.full_name)}!\n"
        f"Single-file (1ta faylli) aiogram 3.x bot tizimiga xush kelibsiz.",
        reply_markup=get_main_keyboard()
    )

@start_router.message(Command("help"))
async def command_help_handler(message: Message) -> None:
    await message.answer("Yordam bo'limi: Quyidagi menulardan foydalaning.")

# --- Echo va Tugmalar Routeri ---
@echo_router.message(F.text == "🚀 Loyiha Haqida")
async def about_project(message: Message):
    await message.answer("Ushbu bot barcha qismlari bitta faylga jamlangan holda server uchun tayyorlandi.")

@echo_router.message(F.text == "📞 Aloqa")
async def contact_us(message: Message):
    await message.answer("Admin bilan bog'lanish: @username")

@echo_router.message()
async def echo_handler(message: Message) -> None:
    try:
        # Kelgan matnli xabarni nusxasini qaytarish
        await message.send_copy(chat_id=message.chat.id)
    except TypeError:
        await message.answer("Men faqat matnli xabarlarni qaytara olaman!")

# =====================================================================
# 4. ASOSIY ISHGA TUSHIRISH (MAIN FUNCTION)
# =====================================================================
async def main() -> None:
    # Bot obyektini xavfsiz sozlamalar bilan yaratish
    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    
    dp = Dispatcher()
    
    # Routers ketma-ketligini ulash (echo har doim oxirida bo'lishi shart)
    dp.include_routers(
        start_router,
        echo_router
    )

    logging.info("Bot muvaffaqiyatli ishga tushmoqda...")
    
    # Avvaldan qolib ketgan update (xabarlarni) tozalash
    await bot.delete_webhook(drop_pending_updates=True)
    
    # Pollingni boshlash
    await dp.start_polling(bot)

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)
    asyncio.run(main())