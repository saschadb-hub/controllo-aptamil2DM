import os
import smtplib
from email.mime.text import MIMEText
import requests
from bs4 import BeautifulSoup

URL = "https://www.dm-drogeriemarkt.it/p/d/2156946/aptamil-latte-di-proseguimento-2-liquido"

SMTP_SERVER = "smtp-mail.outlook.com"
SMTP_PORT = 587
EMAIL_SENDER = os.environ["EMAIL_SENDER"]
EMAIL_PASSWORD = os.environ["EMAIL_APP_PASSWORD"]
EMAIL_RECIPIENT = os.environ["EMAIL_RECIPIENT"]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
}

def send_email(subject: str, body: str) -> None:
    msg = MIMEText(body, "plain", "utf-8")
    msg["Subject"] = subject
    msg["From"] = EMAIL_SENDER
    msg["To"] = EMAIL_RECIPIENT

    with smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=20) as server:
        server.starttls()
        server.login(EMAIL_SENDER, EMAIL_PASSWORD)
        server.send_message(msg)

def check_availability() -> None:
    resp = requests.get(URL, headers=HEADERS, timeout=20)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    page_text = " ".join(soup.get_text().split()).lower()

    is_available = (
        "disponibile per la consegna" in page_text
        and "al momento non disponibile per la consegna" not in page_text
    )

    if is_available:
        send_email(
            subject="Aptamil 2 liquido DISPONIBILE su dm Italia!",
            body=(
                "Il prodotto risulta ora disponibile per la consegna su dm Italia.\n"
                f"Vai subito alla pagina:\n{URL}"
            )
        )
        print("PRODOTTO DISPONIBILE: email inviata.")
    else:
        print("Non disponibile per la consegna al momento.")

if __name__ == "__main__":
    check_availability()
