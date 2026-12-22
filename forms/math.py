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


def is_blackjack_correct(user_text: str, expected: float) -> bool:
    try:
        v = float(user_text.strip().replace(" ", "").replace(",", "."))
    except ValueError:
        return False
    return abs(v - expected) < 1e-9