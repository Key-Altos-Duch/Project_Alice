import os
import smtplib
from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv()


def send_result_email(user_name, variant, count, correct, wrong, elapsed):
    host = os.getenv("SMTP_HOST")
    port = int(os.getenv("SMTP_PORT", "465"))
    user = os.getenv("SMTP_USER")
    password = os.getenv("SMTP_PASS")
    to_addr = os.getenv("MAIL_TO")
    from_name = os.getenv("MAIL_FROM_NAME", "Casino Bot")

    if not all([host, user, password, to_addr]):
        print("Почта не настроена: пуст SMTP_HOST/SMTP_USER/SMTP_PASS/MAIL_TO")
        return

    pct = round(correct / count * 100) if count else 0
    body = (
        f"Тест завершён\n"
        f"Участник: {user_name}\n"
        f"Вариант: {variant}\n"
        f"Примеров: {count}\n"
        f"Правильных: {correct}\n"
        f"Неправильных: {wrong}\n"
        f"Время: {elapsed} с\n"
        f"Итог: {correct} из {count} ({pct}%)\n"
    )

    msg = EmailMessage()
    msg["Subject"] = f"Результат теста — {user_name}"
    msg["From"] = f"{from_name} <{user}>"
    msg["To"] = to_addr
    msg.set_content(body)

    try:
        with smtplib.SMTP_SSL(host, port) as server:
            server.login(user, password)
            server.send_message(msg)
        print("Письмо отправлено на", to_addr)
    except Exception as ex:
        print("Ошибка отправки письма:", ex)