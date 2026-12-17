import os
import smtplib
import ssl
from email.message import EmailMessage
from dotenv import load_dotenv
from datetime import datetime

from pathlib import Path
load_dotenv(Path(__file__).resolve().parent / ".env")


def send_result_email(user_name, variant, count, correct, wrong, elapsed):
    host = os.getenv("SMTP_HOST")
    port = int(os.getenv("SMTP_PORT", "465") or "465")
    user = os.getenv("SMTP_USER")
    password = os.getenv("SMTP_PASS")
    to_addr = os.getenv("MAIL_TO")
    from_name = os.getenv("MAIL_FROM_NAME", "Casino Bot")

    if not all([host, user, password, to_addr]):
        print("Почта не настроена: пуст SMTP_HOST/SMTP_USER/SMTP_PASS/MAIL_TO")
        return
    if port not in (465, 587):
        print(f"Неподдерживаемый SMTP_PORT: {port}, используйте 465 или 587")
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
    if "@" not in user:
       print("SMTP_USER должен быть полным адресом почты, например name@gmail.com")
       return

    try:
        context = ssl.create_default_context()
        if port == 465:
            server = smtplib.SMTP_SSL(host, port, timeout=10, context=context)
        else:
            server = smtplib.SMTP(host, port, timeout=10)
            server.starttls(context=context)
        with server:
            server.login(user, password)
            server.send_message(msg)
        print(f"[{datetime.now():%H:%M:%S}] Письмо отправлено на {to_addr}")
    except smtplib.SMTPAuthenticationError:
        print("Ошибка входа в SMTP: проверьте SMTP_USER и SMTP_PASS — для Gmail нужен пароль приложения, не обычный пароль")
    except smtplib.SMTPConnectError:
        print(f"Не удалось подключиться к {host}:{port} — проверьте SMTP_HOST и SMTP_PORT")
    except (smtplib.SMTPServerDisconnected, TimeoutError, OSError) as ex:
        print(f"Соединение с {host}:{port} разорвано или таймаут: {ex}")
    except Exception as ex:
        print("Ошибка отправки письма:", type(ex).__name__, ex)