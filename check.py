import os
import requests
from bs4 import BeautifulSoup

URL = "https://www.dm-drogeriemarkt.it/p/d/2156946/aptamil-latte-di-proseguimento-2-liquido"

BREVO_API_KEY = os.environ.get("BREVO_API_KEY", "")
EMAIL_SENDER = os.environ.get("EMAIL_SENDER", "")
EMAIL_RECIPIENT = os.environ.get("EMAIL_RECIPIENT", "")

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept-Language": "it-IT,it;q=0.9,en;q=0.8",
}

def send_email(subject: str, body: str) -> None:
    if not (BREVO_API_KEY and EMAIL_SENDER and EMAIL_RECIPIENT):
        print("Variabili Brevo/email non configurate: invio saltato.")
        return

    resp = requests.post(
        "https://api.brevo.com/v3/smtp/email",
        headers={
            "api-key": BREVO_API_KEY,
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        json={
            "sender": {"email": EMAIL_SENDER, "name": "Monitor Aptamil"},
            "to": [{"email": EMAIL_RECIPIENT}],
            "subject": subject,
            "textContent": body,
        },
        timeout=20,
    )
    resp.raise_for_status()

def check_availability() -> None:
    resp = requests.get(URL, headers=HEADERS, timeout=20)
    print(f"HTTP status: {resp.status_code}")
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "html.parser")
    page_text = " ".join(soup.get_text().split()).lower()

    has_unavailable = "al momento non disponibile per la consegna" in page_text
    has_available = "disponibile per la consegna" in page_text and not has_unavailable
    has_product_title = "latte di proseguimento 2 liquido" in page_text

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
