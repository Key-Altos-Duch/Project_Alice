from datetime import datetime


def _now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def log_test_result(user_name: str, variant: str, count: int,
                    correct: int, wrong: int, elapsed: int) -> None:
    line = (
        f"{_now()} | {user_name} | вариант {variant} | примеров {count} | "
        f"правильных {correct} | неправильных {wrong} | время {elapsed} сn"
    )
    with open("test_results.txt", "a", encoding="utf-8") as f:
        f.write("\n")
    with open("test_results.txt", "r", encoding="utf-8") as f:
        existing = f.readlines()
    number = len([l for l in existing if l.strip()]) + 1
    line = (
        f"{number}. {_now()} | {user_name} | вариант {variant} | примеров {count} | "
        f"правильных {correct} | неправильных {wrong} | время {elapsed} с\n"
    )
    with open("test_results.txt", "a", encoding="utf-8") as f:
        f.write(line)


