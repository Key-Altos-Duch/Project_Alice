import random
from typing import Tuple, List
from aiogram.fsm.state import State, StatesGroup


class Form(StatesGroup):
    name = State()


class MathTest(StatesGroup):
    waiting_for_answer = State()


MANDATORY = [5,11,8,17,35]
RANGE_MIN, RANGE_MAX = 1,25


def _pick_mandatory(count: int) -> List[int]:
    """count разных обязательных чисел из пяти, без повторений между скобками."""
    return random.sample(MANDATORY, count)


def _render_bracket(mandatory: int, second: int) -> str:
    """Случайная позиция обязательного числа: (обяз * диапазон) или (диапазон * обяз)."""
    if random.random() < 0.5:
        return f"({mandatory}*{second})"
    return f"({second}*{mandatory})"


def _pick_seconds(count: int) -> List[int]:
    """count чисел 1–30 с суммой ровно 60, распределённых случайно."""
    while True:
        nums = [random.randint(1, 29) for _ in range(count)]
        last = 60 - sum(nums)
        if 1 <= last <= 30:
            nums.append(last)
            random.shuffle(nums)
            return nums


def generate_example(variant: int) -> Tuple[str, int]:
    """variant = 2..5 — сколько скобок. Возвращает (текст примера, правильный ответ)."""
    if variant not in (2, 3, 4, 5):
        raise ValueError(f"variant must be 2..5, got {variant}")

    mandatory = _pick_mandatory(variant)
    if variant in (3, 4, 5):
        seconds = _pick_seconds(variant)
    else:
        seconds = [random.randint(1, 25) for _ in range(variant)]     
    
    parts = [_render_bracket(m, s) for m, s in zip(mandatory, seconds)]
    text = "+".join(parts)                        # (x*y)+(z*w) — без внешнего умножения

    # ответ = сумма произведений; считаем, а не парсим текст
    answer = sum(m * s for m, s in zip(mandatory, seconds))

    return text, answer
    
    
def render_question(index: int, count: int, examples: List[Tuple[str, float]]) -> str:
    if index >= len(examples):
        return f"Пример {index + 1} из {count} (пример не сгенерирован)"
    text, _ = examples[index]          # берём ТОЛЬКО текст, answer — отдельно
    return f"Пример {index + 1} из {count}:     {text}"


BLACKJACK_MIN, BLACKJACK_MAX, BLACKJACK_STEP = 10, 1000, 5


def generate_blackjack_example() -> Tuple[str, float]:
    total = (BLACKJACK_MAX - BLACKJACK_MIN) // BLACKJACK_STEP + 1
    idx = random.randint(0, total - 1)
    s = BLACKJACK_MIN + idx * BLACKJACK_STEP
    text = f"Посчитайте Black Jack на {s}"
    from decimal import Decimal, ROUND_HALF_UP
    q = Decimal(str(s * 1.5)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    answer = int(q) if q == q.to_integral_value() else float(q)       
    return text, answer


def render_blackjack_question(index: int, count: int, examples: List[Tuple[str, float]]) -> str:
    if index >= len(examples):
            return f"Пример {index + 1} из {count} (пример не сгенерирован)"
    text, _ = examples[index]          # берём ТОЛЬКО текст, answer — отдельно
    return f"Пример {index + 1} из {count}:     {text}"


CASH5_MIN, CASH5_MAX = 35, 1400
CASH25_MIN, CASH25_MAX = 35, 1400
EUROPEAN_WHEEL = (
    0, 32, 15, 19, 4, 21, 2, 25, 17, 34, 6, 27, 13, 36, 11, 30, 8, 23, 10,
    5, 24, 16, 33, 1, 20, 14, 31, 9, 22, 18, 29, 7, 28, 12, 35, 3, 26,
)
WHEEL_TRACK_MIN, WHEEL_TRACK_MAX = 0, 36


def generate_cash25_example() -> Tuple[str, int]:
    n = random.randint(CASH25_MIN, CASH25_MAX)
    text = f"Переведите в Cash по 25 данную сумму фишек: {n}"
    return text, n * 25


def render_cash25_question(index: int, count: int, examples: List[Tuple[str, int]]) -> str:
    if index >= len(examples):
        return f"Пример {index + 1} из {count} (пример не сгенерирован)"
    text, _ = examples[index]
    return f"Пример {index + 1} из {count}:     {text}"


def generate_cash5_example() -> Tuple[str, int]:
    n = random.randint(CASH5_MIN, CASH5_MAX)
    text = f"Переведите в Cash по 5 данную сумму фишек: {n}"
    return text, n * 5


def render_cash5_question(index: int, count: int, examples: List[Tuple[str, int]]) -> str:
    if index >= len(examples):
        return f"Пример {index + 1} из {count} (пример не сгенерирован)"
    text, _ = examples[index]
    return f"Пример {index + 1} из {count}:     {text}"


def generate_wheel_track_example() -> Tuple[str, str]:
    c = random.randint(0, 36)
    span = len(EUROPEAN_WHEEL)
    idx = EUROPEAN_WHEEL.index(c)
    left2 = EUROPEAN_WHEEL[(idx - 2) % span]
    left1 = EUROPEAN_WHEEL[(idx - 1) % span]
    right1 = EUROPEAN_WHEEL[(idx + 1) % span]
    right2 = EUROPEAN_WHEEL[(idx + 2) % span]
    text = f"Введите соседей числа {c}"
    answer = f"{left2} {left1} {c} {right1} {right2}"
    return text, answer


def generate_wheel_track_test() -> List[Tuple[str, str]]:
    numbers = list(range(0, 37))
    random.shuffle(numbers)
    return [generate_wheel_track_example_for(n) for n in numbers]


def generate_wheel_track_example_for(c: int) -> Tuple[str, str]:
    span = len(EUROPEAN_WHEEL)
    idx = EUROPEAN_WHEEL.index(c)
    left2 = EUROPEAN_WHEEL[(idx - 2) % span]
    left1 = EUROPEAN_WHEEL[(idx - 1) % span]
    right1 = EUROPEAN_WHEEL[(idx + 1) % span]
    right2 = EUROPEAN_WHEEL[(idx + 2) % span]
    text = f"Введите соседей числа {c}"
    answer = f"{left2} {left1} {c} {right1} {right2}"
    return text, answer


def render_wheel_track_question(index: int, count: int, examples: List[Tuple[str, str]]) -> str:
    if index >= len(examples):
        return f"Пример {index + 1} из {count} (пример не сгенерирован)"
    text, _ = examples[index]
    return f"Пример {index + 1} из {count}:     {text}"


def is_blackjack_correct(user_text: str, expected: float) -> bool:
    try:
        v = float(user_text.strip().replace(" ", "").replace(",", "."))
    except ValueError:
        return False
    return abs(v - expected) < 1e-9


def normalize_wheel_track(text: str) -> str:
    return " ".join(text.strip().split()).upper()


def is_wheel_track_correct(user_text: str, expected: str) -> bool:
    return normalize_wheel_track(user_text) == normalize_wheel_track(expected)
