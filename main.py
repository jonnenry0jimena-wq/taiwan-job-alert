import time
import requests
from datetime import datetime
from bs4 import BeautifulSoup

# =========================
# CONFIG
# =========================

BOT_TOKEN = "PUT_NEW_BOT_TOKEN_HERE"
CHAT_ID = "PUT_CHAT_ID_HERE"

CHECK_INTERVAL = 300

URL = "https://portal.dmw.gov.ph/G2GPostings/GovtoGovAppointment/CountryRSFList.aspx"

# =========================
# LOG
# =========================

def write_log(message):

    text = f"[{datetime.now()}] {message}"

    print(text)

    with open(
        "logs.txt",
        "a",
        encoding="utf-8"
    ) as file:

        file.write(text + "\n")


# =========================
# TELEGRAM
# =========================

def send_telegram(message):

    try:

        requests.post(
            f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
            data={
                "chat_id": CHAT_ID,
                "text": message
            },
            timeout=10
        )

    except Exception as error:

        write_log(
            f"Telegram Error: {error}"
        )


# =========================
# DOWNLOAD PAGE
# =========================

def download_page():

    response = requests.get(
        URL,
        timeout=20,
        headers={
            "User-Agent": "Mozilla/5.0"
        }
    )

    response.raise_for_status()

    return response.text


# =========================
# EXTRACT VISIBLE CONTENT
# =========================

def extract_content(html):

    soup = BeautifulSoup(
        html,
        "html.parser"
    )

    section = soup.find(
        "section",
        class_="services"
    )

    if section:

        content = section.get_text(
            strip=True
        )

        return content

    return ""


# =========================
# SNAPSHOT
# =========================

def load_previous_snapshot():

    try:

        with open(
            "page_snapshot.txt",
            "r",
            encoding="utf-8"
        ) as file:

            return file.read()

    except:

        return ""


def save_snapshot(html):

    with open(
        "page_snapshot.txt",
        "w",
        encoding="utf-8"
    ) as file:

        file.write(html)


# =========================
# CHECK PAGE
# =========================

def check_page():

    write_log(
        "Checking Taiwan page"
    )

    current_html = download_page()

    previous_html = load_previous_snapshot()

    current_content = extract_content(
        current_html
    )

    previous_content = extract_content(
        previous_html
    )

    print(
        "OLD:",
        repr(previous_content)
    )

    print(
        "NEW:",
        repr(current_content)
    )

    if previous_html == "":

        save_snapshot(
            current_html
        )

        write_log(
            "Initial snapshot saved"
        )

        return

    if current_content != previous_content:

        write_log(
            "VISIBLE CONTENT CHANGED"
        )

        send_telegram(
            "🚨 Taiwan DMW page content changed!:https://portal.dmw.gov.ph/G2GPostings/GovtoGovAppointment/CountryRSFList.aspx"
        )

        save_snapshot(
            current_html
        )

    else:

        write_log(
            "No visible change"
        )


# =========================
# MAIN LOOP
# =========================

write_log(
    "System Started"
)

while True:

    try:

        check_page()

    except Exception as error:

        write_log(
            f"Error: {error}"
        )

    time.sleep(
        CHECK_INTERVAL
    )