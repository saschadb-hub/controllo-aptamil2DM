import os
import smtplib
from email.mime.text import MIMEText
from playwright.sync_api import sync_playwright

URL = "https://www.dm-drogeriemarkt.it/p/d/2156946/aptamil-latte-di-proseguimento-2-liquido"

GMAIL_SENDER = os.environ.get("GMAIL_SENDER", "")
GMAIL_APP_PASSWORD = os.environ.get("GMAIL_APP_PASSWORD", "")
EMAIL_RECIPIENT = os.environ.get("EMAIL_RECIPIENT", "sascha84@live.it")


def send_email(subject: str, body: str) -> None:
    if not (GMAIL_SENDER and GMAIL_APP_PASSWORD and EMAIL_RECIPIENT):
        print("Credenziali Gmail non impostate: invio email saltato.")
        return

    msg = MIMEText(body, "plain", "utf-8")
    msg["Subject"] = subject
    msg["From"] = GMAIL_SENDER
    msg["To"] = EMAIL_RECIPIENT

    with smtplib.SMTP("smtp.gmail.com", 587, timeout=20) as server:
        server.starttls()
        server.login(GMAIL_SENDER, GMAIL_APP_PASSWORD)
        server.send_message(msg)


def check_availability() -> None:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            locale="it-IT",
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        )
        page = context.new_page()
        page.goto(URL, wait_until="domcontentloaded", timeout=30000)
        page.wait_for_timeout(5000)
        page_text = " ".join(page.inner_text("body").split()).lower()
        browser.close()

    has_product_title = "latte di proseguimento 2 liquido" in page_text
    has_unavailable = "al momento non disponibile per la consegna" in page_text
    has_available = "disponibile per la consegna" in page_text and not has_unavailable

    print(f"Titolo trovato: {has_product_title}")
    print(f"Testo 'non disponibile' trovato: {has_unavailable}")
    print(f"Testo 'disponibile per la consegna' trovato: {has_available}")

    if has_product_title and has_available:
        send_email(
            subject="Aptamil 2 liquido DISPONIBILE su dm Italia!",
            body=(
                "Il prodotto risulta ora disponibile per la consegna su dm Italia.\n"
                f"Vai subito alla pagina:\n{URL}"
            ),
        )
        print("PRODOTTO DISPONIBILE: email inviata.")
    else:
        print("Prodotto NON disponibile oppure pagina non caricata per intero.")


if __name__ == "__main__":
    check_availability()
