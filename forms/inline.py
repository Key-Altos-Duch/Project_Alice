from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def get_sub_inline_keyboard():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Подписаться☑️")]
        ]
    )

    return keyboard


def get_math_inline_keyboard():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Roulette", callback_data="roulette"), InlineKeyboardButton(text="Black Jack", callback_data="black_jack")],
            [InlineKeyboardButton(text="Poker", callback_data="Out of order"), InlineKeyboardButton(text="Baccarat", callback_data="Out of order")]

        ]
    )
    return keyboard


def get_time_Limit_Keyboard():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="С ограничением", callback_data="yes"),
             InlineKeyboardButton(text="Без ограничения", callback_data="no_roulette")]
        ]
    )

    return keyboard


def get_time_Limit_Keyboard_BlackJack():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="С ограничением", callback_data="yes_blackjack"),
             InlineKeyboardButton(text="Без ограничения", callback_data="no_blackjack")]
        ]
    )
    return keyboard


def get_training_inline_keyboard():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Cash 5", callback_data="training_cash_5"),
             InlineKeyboardButton(text="Cash 25", callback_data="training_cash_25")],
            [InlineKeyboardButton(text="2(a*b)", callback_data="variant_2"),
             InlineKeyboardButton(text="3(a*b)", callback_data="variant_3")],
            [InlineKeyboardButton(text="4(a*b)", callback_data="variant_4"),
             InlineKeyboardButton(text="5(a*b)", callback_data="variant_5")],
            [InlineKeyboardButton(text="Series", callback_data="training_series"),
             InlineKeyboardButton(text="Completes", callback_data="training_completes")],
            [InlineKeyboardButton(text="Wheel track", callback_data="training_wheel_track"),
             InlineKeyboardButton(text="Visual count", callback_data="training_visual_count")]
        ]
    )
    return keyboard

def get_count_inline_keyboard():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="5", callback_data="count=5"),
             InlineKeyboardButton(text="10", callback_data="count=10")],
            [InlineKeyboardButton(text="25", callback_data="count=25"),
             InlineKeyboardButton(text="50", callback_data="count=50")],
             [InlineKeyboardButton(text="100", callback_data="count=100")]
        ]
    )
    return keyboard



def get_numeric_keyboard() -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="1", callback_data="num:1"),
                InlineKeyboardButton(text="2", callback_data="num:2"),
                InlineKeyboardButton(text="3", callback_data="num:3"),
            ],
            [
                InlineKeyboardButton(text="4", callback_data="num:4"),
                InlineKeyboardButton(text="5", callback_data="num:5"),
                InlineKeyboardButton(text="6", callback_data="num:6"),
            ],
            [
                InlineKeyboardButton(text="7", callback_data="num:7"),
                InlineKeyboardButton(text="8", callback_data="num:8"),
                InlineKeyboardButton(text="9", callback_data="num:9"),
            ],
            [
                InlineKeyboardButton(text=".", callback_data="num:dot"),
                InlineKeyboardButton(text="0", callback_data="num:0"),
                InlineKeyboardButton(text="Пробел", callback_data="num:space"),
            ],
             [
                InlineKeyboardButton(text="⌫", callback_data="num:backspace"),
                InlineKeyboardButton(text="C", callback_data="num:backspaceall"),
                InlineKeyboardButton(text="Ввод", callback_data="num:enter"),
            ],
        ]
    )
    return keyboard


def get_cash_payment_keyboard():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="With payment", callback_data="cash_with"),
             InlineKeyboardButton(text="Without payment", callback_data="cash_without")]
        ]
    )
    return keyboard


def get_wheel_track_keyboard():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Начать тест", callback_data="wheel_track_start")]
        ]
    )
    return keyboard