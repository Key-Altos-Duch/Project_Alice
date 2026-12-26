from aiogram import Router, F
import time
from aiogram.filters import Command
from aiogram.filters.callback_data import CallbackData
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    Message,
    CallbackQuery,
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton

)
from forms.user import Form
from forms.inline import (get_math_inline_keyboard, get_time_Limit_Keyboard, get_training_inline_keyboard,
                          get_count_inline_keyboard, get_numeric_keyboard, get_time_Limit_Keyboard_BlackJack,
                          get_cash_payment_keyboard, get_wheel_track_keyboard)
from forms.math import (generate_example, render_question, MathTest, generate_blackjack_example,
                         render_blackjack_question, generate_cash5_example, render_cash5_question,
                         render_cash25_question, generate_cash25_example, generate_wheel_track_example,
                         render_wheel_track_question, is_wheel_track_correct, generate_wheel_track_test,
                         generate_wheel_track_example_for)
from forms.result_logger import log_test_result
from forms.reply import get_main_reply_keyboard
from aiogram.fsm.context import FSMContext
from forms.mail import send_result_email


class BlackJackTest(StatesGroup):
    waiting_for_answer = State()


class Cash5Test(StatesGroup):
    waiting_for_answer = State()


class WheelTrackTest(StatesGroup):
    waiting_for_answer = State()


router = Router() #так назначаются переменные, роутер нужен для того чтобы бот мог понять какие команды нужно выполнить


@router.callback_query(F.data == "roulette")
async def proccess_roulette(callback: CallbackQuery):
    await callback.message.answer(
        "Желаете установить ограничение по времени?",
        reply_markup=get_time_Limit_Keyboard()
    )
    await callback.answer()


@router.callback_query(F.data == "black_jack")
async def process_black_jack(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer(
        "Желаете установить ограничение по времени?",
        reply_markup=get_time_Limit_Keyboard_BlackJack()
    )
    await callback.answer()
    await state.update_data(training="black_jack")


@router.callback_query(F.data == "no_roulette")
async def process_no_limit_roulette(callback: CallbackQuery):
    await callback.message.answer(
        "Выберите тренировку",
        reply_markup=get_training_inline_keyboard(),
    )
    await callback.answer()


@router.callback_query(F.data == "no_blackjack")
async def process_no_limit_blackjack(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer(
        "Выберите количество примеров",
        reply_markup=get_count_inline_keyboard()
    )
    await callback.answer()
    await state.update_data(training="black_jack")


@router.callback_query(F.data == "training_cash_5")
async def process_cash5_start(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer(
        "Выберите вид тренировки",
        reply_markup=get_cash_payment_keyboard(),
    )
    await callback.answer()
    await state.update_data(training="cash5")

@router.callback_query(F.data == "training_cash_25")
async def process_cash25_start(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer(
        "Выберите вид тренировки",
        reply_markup=get_cash_payment_keyboard(),
    )
    await callback.answer()
    await state.update_data(training="cash5")
    await state.update_data(training="cash25")


@router.callback_query(F.data == "wheel_track_start")
async def process_wheel_track_start(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    user_name = callback.from_user.full_name if callback.from_user else "без имени"
    examples = generate_wheel_track_test()          # 37 вопросов, 0–36 в случайном порядке
    answers = [ans for _, ans in examples]

    await state.update_data(
        math_examples=examples,
        math_user_name=user_name,
        math_answers=answers,
        math_index=0,
        math_count=37,
        math_answer=answers[0],
        math_draft="",
        math_correct=0,
        math_wrong=0,
        math_start_ts=int(time.time()),
        math_mode="wheel_track",
    )
    await state.set_state(WheelTrackTest.waiting_for_answer)
    await callback.message.answer(
        text=render_wheel_track_question(0, 37, examples),
        reply_markup=get_numeric_keyboard(),
    )


@router.callback_query(F.data == "training_wheel_track")
async def process_wheel_track_info(callback: CallbackQuery):
    await callback.message.answer(
        "В данном тесте вам необходимо ввести два соседних номера с каждой стороны числа которое будет отображено по часовой стрелке. "
        "Числа необходимо вводить через \"Пробел\". Например: Введите соседей числа C.\n"
        "Ввод должен быть в следующем формате - A B C D E.\n"
        "Est bonne chance mon comrade.",
        reply_markup=get_wheel_track_keyboard(),
    )
    await callback.answer()


@router.callback_query(F.data == "cash_without")
async def process_cash5_without(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer(
        "Выберите количество примеров",
        reply_markup=get_count_inline_keyboard(),
    )
    await callback.answer()

@router.callback_query(lambda c: c.data == "Out of order")
async def proccess_more_info(callback: CallbackQuery):
    await callback.message.answer("Данный раздел находится в разработке🛠")
    await callback.answer()


@router.callback_query(lambda c: c.data and c.data.startswith("variant_"))
async def process_training_count(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.update_data(training=callback.data)
    await callback.message.answer(
        "Выберите количество примеров",
        reply_markup=get_count_inline_keyboard(),
    )


@router.callback_query(lambda c: c.data and c.data.startswith("count="))
async def process_count(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    count = int(callback.data.split("=", 1)[1])
    user_name = callback.from_user.full_name if callback.from_user else "без имени"
    training = (await state.get_data()).get("training")
    if training and training.startswith("variant_"):
        try:
            variant = int(training.split("_", 1)[1])
        except ValueError:
            variant = None
    else:
        variant = None
    if training == "black_jack":
        examples, answers = [], []
        for _ in range(count):
            text, ans = generate_blackjack_example()
            examples.append((text, ans))
            answers.append(ans)

        await state.update_data(
            math_examples=examples,
            math_user_name=user_name,
            math_answers=answers,
            math_index=0,
            math_count=count,
            math_answer=answers[0],
            math_draft="",
            math_correct=0,
            math_wrong=0,
            math_start_ts=int(time.time()),
            math_mode="blackjack",          # метка, какой тест идёт
        )
        await state.set_state(BlackJackTest.waiting_for_answer)
        await callback.message.answer(
            text=render_blackjack_question(0, count, examples),
            reply_markup=get_numeric_keyboard(),
        )
        await callback.answer()
        return

    if training not in ("black_jack", "cash5", "cash25") and variant not in (2, 3, 4, 5):
        await callback.message.answer(
            "Выберите тренировку",
            reply_markup=get_training_inline_keyboard(),
        )
        await callback.answer()
        return

    if training == "cash5":
        examples, answers = [], []
        for _ in range(count):
            text, ans = generate_cash5_example()
            examples.append((text, ans))
            answers.append(ans)

        await state.update_data(
            math_examples=examples,
            math_user_name=user_name,
            math_answers=answers,
            math_index=0,
            math_count=count,
            math_answer=answers[0],
            math_draft="",
            math_correct=0,
            math_wrong=0,
            math_start_ts=int(time.time()),
            math_mode="cash5",
        )
        await state.set_state(Cash5Test.waiting_for_answer)
        await callback.message.answer(
            text=render_cash5_question(0, count, examples),
            reply_markup=get_numeric_keyboard(),
        )
        await callback.answer()
        return

    if training == "cash25":
        examples, answers = [], []
        for _ in range(count):
            text, ans = generate_cash25_example()
            examples.append((text, ans))
            answers.append(ans)

        await state.update_data(
            math_examples=examples,
            math_user_name=user_name,
            math_answers=answers,
            math_index=0,
            math_count=count,
            math_answer=answers[0],
            math_draft="",
            math_correct=0,
            math_wrong=0,
            math_start_ts=int(time.time()),
            math_mode="cash25",
        )
        await state.set_state(Cash5Test.waiting_for_answer)
        await callback.message.answer(
            text=render_cash25_question(0, count, examples),
            reply_markup=get_numeric_keyboard(),
        )
        await callback.answer()
        return
    
    examples, answers = [], []
    for _ in range(count):
        text, ans = generate_example(variant)
        examples.append((text, ans))
        answers.append(ans)

    await state.update_data(
    math_examples=examples,
    math_user_name=user_name,
    math_answers=answers,
    math_index=0,
    math_count=count,
    math_answer=answers[0],
    math_draft="",
    math_correct=0,
    math_wrong=0,
    math_start_ts=int(time.time()),    
)
    await state.set_state(MathTest.waiting_for_answer)
    await callback.message.answer(         # новое сообщение, не edit_text
        text=render_question(0, count, examples),
        reply_markup=get_numeric_keyboard(),
    )
    await callback.answer()
    return
    

DIGITS = {"1", "2", "3", "4", "5", "6", "7", "8", "9", "0"}


def _answers_equal(user_text: str, correct) -> bool:
    try:
        u = float(user_text.strip().replace(",", "."))
    except ValueError:
        return False
    if isinstance(correct, (int, float)):
        return abs(u - float(correct)) < 1e-9
    return str(user_text).strip() == str(correct).strip()


def fmt_time(seconds: int) -> str:
    if seconds < 60:
        return f"{seconds} с"
    minutes = seconds // 60
    rest = seconds % 60
    if rest:
        return f"{minutes} мин {rest} с"
    return f"{minutes} мин"


@router.callback_query(F.data == "num:enter")
async def numeric_enter(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    draft = (data.get("math_draft") or "").strip()
    if not draft:
        await callback.answer("Введите хотя бы одну цифру", show_alert=True)
        return
    correct = data.get("math_answer")

    if data.get("math_mode") == "wheel_track":
        if is_wheel_track_correct(draft, correct):
            data["math_correct"] += 1
        else:
            data["math_wrong"] += 1
        await state.update_data(**data)
        await callback.answer()
        await send_next_question(callback.message, state)
        return

    if _answers_equal(draft, correct):
        data["math_correct"] += 1
    else:
        data["math_wrong"] += 1
    await state.update_data(**data)
    await callback.answer()
    await send_next_question(callback.message, state)


@router.callback_query(F.data == "num:backspace")
async def numeric_backspace(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    draft = (data.get("math_draft") or "")
    if not draft:
        await callback.answer("Пусто", show_alert=True)
        return
    draft = draft[:-1]
    await state.update_data(math_draft=draft)
    await callback.message.edit_text(
        text=render_question(data["math_index"], data["math_count"], data["math_examples"])
        + f"\n\nНабрано: {draft}",
        reply_markup=get_numeric_keyboard(),
    )
    await callback.answer()


@router.callback_query(F.data == "num:backspaceall")
async def numeric_backspace_all(callback: CallbackQuery, state: FSMContext):
    await state.update_data(math_draft="")
    await callback.message.edit_text(
        text=render_question(
            (await state.get_data())["math_index"],
            (await state.get_data())["math_count"],
            (await state.get_data())["math_examples"],
        )
        + "\n\nНабрано: ",
        reply_markup=get_numeric_keyboard(),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("num:") & ~F.data.in_(["num:enter", "num:dot", "num:space"]))
async def numeric_digit(callback: CallbackQuery, state: FSMContext):
    digit = callback.data.split(":", 1)[1]
    if digit not in DIGITS:
        await callback.answer()
        return
    data = await state.get_data()
    draft = (data.get("math_draft") or "") + digit
    await state.update_data(math_draft=draft)
    await callback.message.edit_text(
        text=render_question(data["math_index"], data["math_count"], data["math_examples"])
         + "\n\nНабрано: " + draft,
        reply_markup=get_numeric_keyboard(),
    )
    await callback.answer()


@router.callback_query(F.data == "num:dot")
async def numeric_dot(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    draft = (data.get("math_draft") or "")
    if "." in draft:
        await callback.answer("Точка уже есть", show_alert=True)
        return
    draft += "."
    await state.update_data(math_draft=draft)
    await callback.message.edit_text(
        text=render_question(data["math_index"], data["math_count"], data["math_examples"])
        + f"\nНабрано: {draft}",
        reply_markup=get_numeric_keyboard(),
    )
    await callback.answer()


@router.callback_query(F.data == "num:space")
async def numeric_space(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    draft = (data.get("math_draft") or "") + " "
    await state.update_data(math_draft=draft)
    await callback.message.edit_text(
        text=render_question(data["math_index"], data["math_count"], data["math_examples"])
        + f"\n\nНабрано: {draft}",
        reply_markup=get_numeric_keyboard()
    )
    await callback.answer()

@router.message( F.text, ~F.text.startswith("/"), ~F.text.lower().contains("главное меню"))
async def proccess_answer(message: Message, state: FSMContext):
    data = await state.get_data()
    if data.get("math_index") is None:
        return

    if data.get("math_mode") == "wheel_track":
        text = (message.text or "").strip()
        if not text:
            await message.answer("Введите 5 чисел через пробел")
            return
        correct = data.get("math_answer")
        if is_wheel_track_correct(text, correct):
            data["math_correct"] += 1
        else:
            data["math_wrong"] += 1
        data["math_draft"] = ""
        await state.update_data(**data)
        await send_next_question(message, state)
        return
    
    text = (message.text or "").strip().replace("\u00a0", "").replace(" ", "")
    if not text:
        await message.answer("Введите число")
        return

    user_answer = None
    try:
        user_answer = int(text)
    except ValueError:
        try:
            f = float(text)
            user_answer = int(f) if f.is_integer() else f
        except ValueError:
            pass

    if user_answer is None:
        draft = (data.get("math_draft") or "").strip().replace(" ", "")
        if draft:
            try:
                user_answer = int(draft)
            except ValueError:
                try:
                    f = float(draft)
                    user_answer = int(f) if f.is_integer() else f
                except ValueError:
                    pass

    if user_answer is None:
        await message.answer("Введите число")
        return

    correct = data.get("math_answer")
    if _answers_equal(str(user_answer), correct):
        data["math_correct"] += 1
    else:
        data["math_wrong"] += 1
    data["math_draft"] = ""
    await state.update_data(**data)
    await send_next_question(message, state)
    

async def check_answer(call, state, draft):
    data = await state.get_data()
    correct = data.get("math_answer")
    if str(draft).strip() == str(correct):
        data["math_correct"] += 1
    else:
        data["math_wrong"] += 1
    await state.update_data(**data)
    await send_next_question(call.message, state)


async def send_next_question(message, state):
    data = await state.get_data()
    index = data["math_index"] + 1
    if data.get("math_mode") == "blackjack":
       text = render_blackjack_question(index, data["math_count"], data["math_examples"])
    elif data.get("math_mode") == "cash5":
       text = render_cash5_question(index, data["math_count"], data["math_examples"])
    elif data.get("math_mode") == "cash25":
       text = render_cash25_question(index, data["math_count"], data["math_examples"])
    elif data.get("math_mode") == "wheel_track":
       text = render_wheel_track_question(index, data["math_count"], data["math_examples"])
    else:
       text = render_question(index, data["math_count"], data["math_examples"])
    if index >=data["math_count"]:
        return await finish_test(message, state)
    await state.update_data(
        math_index=index,
        math_answer=data["math_answers"][index],
        math_draft="",
    )
    
    await message.answer(text=text, reply_markup=get_numeric_keyboard())


async def finish_test(message, state): #то что в скобках называется "параметр функции"
    data = await state.get_data()
    elapsed = int(time.time() - data ["math_start_ts"])
    correct = data["math_correct"]
    wrong = data["math_wrong"]
    training = data.get("training") or ""
    if training == "black_jack":
      variant = "black_jack"
    elif training == "cash5":
      variant = "cash5"
    elif training == "cash25":
      variant = "cash25"
    elif training == "wheel_track":
      variant = "wheel_track"
    elif training.startswith("variant_"):
      variant = training.split("_", 1)[-1]
    else:
      variant = "2"
    count = data["math_count"]
    user_name = data.get("math_user_name") or "без имени"
    pct = round(correct / count * 100) if count else 0
    await message.answer(
        f"💪Тест завершён\n"
        f"✅Правильных: {correct}\n"
        f"❌ Неправильных: {wrong}\n"
        f"⏱️ Время: {fmt_time(elapsed)}\n"
        f"📊 Итог: {correct} из {count} ({pct}%)"
    )
    log_test_result(user_name, variant, count, correct, wrong, elapsed)
    await send_result_email(user_name, variant, count, correct, wrong, elapsed)
   


@router.message(Command("start"))
@router.message(F.text.lower() == "главное меню 🔙")
async def start(message: Message, state: FSMContext):
    await message.answer("Приветствую комрад. Данный бот сделан исключительно для сотрудников Rix Casino(Армения) все разделы находятся в разработке, но если перейти в каждый из них, то ты увидишь для чего они будут нужны. работает только раздел /math перейдя в него ты сможешь потренироваться в развитии своих дилерских навыком. Bonne Chance mon comrade\n"
                         "Ниже приведён список команд для дальнейшего взаимодействия👇\n"
                         "/about - основная информация о казино🎰\n"
                         "/behavior - правила поведения и внешний вид👍\n"
                         "/CV - для отправки резюме🧾\n"
                         "/test - тестовая кнопка1\n"
                         "/channelmain - основной канал‼️\n" 
                         "/chatsmoke - чат-курилка🚬\n" 
                         "/events - календарь событий🎉\n"
                         "/faq - часто задаваемые вопросы🎲\n"
                         "/feedback - предложения по улучшению работы бота💌\n"
                         "/feedbackcasino - предложения по улучшению работы казино📩\n"
                         "/head - руководство казино👔\n"
                         "/math - тренажер для счёта♥️\n"
                         "/menu - для заказа еды на смене🍗\n"      
                         "/numbers - основные телефонные номера☎️\n"
                         "/restrict - всё что запрещено‼️\n"                             
                         "/sop - правила ведения игр📝\n"                    
                         "/transfer - расписание автобусов🚌\n"
                         "/tax - штрафы и взыскания💶\n"                         
                         "В любой непонятной ситуации пиши или жми /start",
                         reply_markup=get_main_reply_keyboard())


@router.message(Command("about"))
async def about(message: Message): # `message.answer` это именно ответ в чат, а не возврат значения
    await message.answer("Данный раздел находится в разработке🛠\n"
    "В данном разделе будет содержаться общая информация о казино Rix (какие игры, кол-во игровых столов, слот-автоматов, сколько можно ставить, информация о залах и другая информация которой должен владеть рядовой сотрудник казино)")


@router.message(Command("behavior"))
async def about(message: Message):
    await message.answer("Данный раздел находится в разработке🛠\n"
    "В данном разделе будут прописаны основные правила поведения, внешний вид сотрудников, правила любезности и профессиональные качества которые ценит компания и к которым хочет чтобы стремился каждый сотрудник")


@router.message(Command("CV"))
async def about(message: Message):
    await message.answer("Данный раздел находится в разработке🛠\n"
    "Данный раздел будет сделан для удобства работы менеджера по персоналу")


@router.message(Command("channelmain"))
async def about(message: Message):
    await message.answer("Данный раздел находится в разработке🛠\n"
    "При нажатии на данную кнопку сотрудник будет переведён на основной канал с последней актуальной информацией - изменение любых положений казино, график, чаевые, расписание автобусов, любых операций связанных с играми и прочее. в данный чат смогут писать только сотрудники администрации Pit, Manager, Head. остальные сотрудники смогут только оставлять комментарии под постами и реакции")



@router.message(Command("chatsmoke"))
async def about(message: Message):
    await message.answer("Данный раздел находится в разработке🛠\n"
    "чат-курилка для всех сотрудников, подписка будет осуществляться по желанию, разговоры на любые темы")



@router.message(Command("events"))
async def about(message: Message):
    await message.answer("Данный раздел находится в разработке🛠\n"
    "Информация о любых ближайших событиях в казино - розыгрыши, новый год, ближайшие акции, привелегии для игроков и прочее")



@router.message(Command("faq"))
async def about(message: Message):
    await message.answer("Данный раздел находится в разработке🛠\n"
    "На любом веб-сайте вы встретите раздел FAQ он же Friquency asked questions-часто задаваемые вопросы. тут они и будут прописаны когда сформируются самые часто задаваемые из них")



@router.message(Command("feedback"))
async def about(message: Message):
    await message.answer("Данный раздел находится в разработке🛠\n"
    "Данная кнопка будет переводить сотрудника в чат где он раз в неделю сможет написать предложения по улучшению работы данной программы или пролайкать уже существующие предложения, для того чтобы реально понять что более нравится и хотелось бы видеть людям")



@router.message(Command("feedbackcasino"))
async def about(message: Message):
    await message.answer("Данный раздел находится в разработке🛠\n"
    "Данная кнопка будет переводить сотрудника в чат по улучшению работы казино в который каждый сотрудник сможет писать раз в неделю или ставить лайки на уже существующие предложения как открыто так и анонимно")



@router.message(Command("head"))
async def about(message: Message):
    await message.answer("Данный раздел находится в разработке🛠\n"
    "Данный раздел будет посвящен одному простому и понятному положению - начальство нужно знать в лицо! Раздел будет содержать фотографии руководителей, краткую биографию и что-либо ещё что касается руководства")



@router.message(Command("menu"))
async def about(message: Message):
    await message.answer("Данный раздел находится в разработке🛠\n"
    "Кнопка при нажатии на которую будет показываться контекстное менб с выбором категорий - напитки, салаты и другие блюда, если будет возможность у сотрудников заказывать еду на смене, то они смогут посмотреть как еда выглядит, узнать цену, состав блюда. так же возможно будет реализована оплата прямо через данную программу с помощью банковской карты")



@router.message(Command("numbers"))
async def about(message: Message):
    await message.answer("Данный раздел находится в разработке🛠\n"
    "Раздел с информацией основных номеров телефонов казино - пит, бухгалтерия, отдел кадров, ресепшн и прочих которые будут необходимы сотрудникам")



@router.message(Command("restrict"))
async def about(message: Message):
    await message.answer("Данный раздел находится в разработке🛠\n"
    "Раздел с информацией о всём что запрещено в казино в любых проявлениях")



@router.message(Command("sop"))
async def about(message: Message):
    await message.answer("Данный раздел находится в разработке🛠\n"
    "Раздел с правилами ведения игр с удобным контекстным менб для выбора игр, конкретных операций (рулетка - зачистка, оплата, работа с треком, black jack - оплата, раскрытие ставок, шафл и прочее")



@router.message(Command("transfer"))
async def about(message: Message):
    await message.answer("Данный раздел находится в разработке🛠\n"
    "Всё что связано связано с транспортом в казино и обратно, номера водителей, откуда отходит, в какое время, так же возможна привязка остановок к Яндекс.карты, ДубльГИС, Google.maps или с другими сервисами георгафических карт")



@router.message(Command("tax"))
async def about(message: Message):
    await message.answer("Данный раздел находится в разработке🛠")


#@router.message(Command("feedback"))
#async def feedback(message: Message, state: FSMContext):
#    await message.answer("Приветствую.\n"
#                         "Спасибо что заглянул в данный раздел.\n"
#                         "Элис мой первый проект в области программирования. Я постоянно работаю над её улучшением и всегда благодарен обратной связи, введи в поле ниже свои предложения, так же не забудь указать своё имя и фамилию. После твоё сообщение будет отправленно мне на почту.\n"
#                         "С Уважением Воронин Семён est bonne chance mon comrade")
#    await message.state.set_state(Form.name)
#    await state.clear()


@router.message(Form.name, F.text)
async def proccess_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)


@router.message(Command("math"))
async def math_start(message: Message, state: FSMContext):
    await message.answer("Выберите игру для тренировки",
                         reply_markup=get_math_inline_keyboard())


@router.message()
async def mess(message: Message):
    await message.answer("Некорректная команда\n"
                         "Пожалуйста нажмите 👉 /start")

