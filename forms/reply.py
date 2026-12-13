from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


def get_main_reply_keyboard():
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Главное меню 🔙")]
        ],
        resize_keyboard=True
    )

    return keyboard