import os
import time
import random
from datetime import datetime, timedelta

import pandas as pd
import requests
from dotenv import load_dotenv
from tqdm import tqdm

from helpers.formatWhatsapp import clean_phone
from helpers.formatRupiah import format_rupiah
# ==================================================
# LOAD ENV
# ==================================================

load_dotenv()

API_KEY = os.getenv("API_KEY")
BASE_URL = os.getenv("BASE_URL")
SESSION_NAME = os.getenv("SESSION_NAME")

if not API_KEY:
    raise ValueError("API_KEY tidak ditemukan di file .env")

if not BASE_URL:
    raise ValueError("BASE_URL tidak ditemukan di file .env")

if not SESSION_NAME:
    raise ValueError("SESSION_NAME tidak ditemukan di file .env")


# ==================================================
# LOG SYSTEM (1 FILE PER HARI)
# ==================================================

def get_log_file():
    date_str = datetime.now().strftime("%Y-%m-%d")
    os.makedirs("logs", exist_ok=True)
    return f"logs/{date_str}.csv"


def save_log(data):
    filename = get_log_file()
    file_exists = os.path.exists(filename)

    pd.DataFrame([data]).to_csv(
        filename,
        mode="a",
        header=not file_exists,
        index=False,
        encoding="utf-8-sig",
    )

def load_message_template():
    try:
        with open(
            "templates/message.txt",
            "r",
            encoding="utf-8"
        ) as file:
            return file.read()

    except FileNotFoundError:
        raise ValueError(
            "File message.txt tidak ditemukan"
        )

# ==================================================
# LOAD DATA
# ==================================================

try:
    data = pd.read_csv("templates/contacts.csv")
except Exception as e:
    raise ValueError(f"Gagal membaca contacts.csv: {e}")

total = len(data)


# ==================================================
# TEMPLATE PESAN
# ==================================================

template_message = load_message_template()

# ==================================================
# PROCESS
# ==================================================

success_count = 0
failed_count = 0
start_time = datetime.now()

print("\n" + "=" * 60)
print("         WHATSAPP BLASTING APPLICATION")
print("=" * 60)
print(f"Tanggal     : {start_time:%Y-%m-%d %H:%M:%S}")
print(f"Session     : {SESSION_NAME}")
print(f"Total Data  : {total}")
print(f"Log File    : {get_log_file()}")
print("=" * 60)
print("Memulai proses blasting...\n")

for index, row in enumerate(
    tqdm(
        data.to_dict("records"),
        total=total,
        desc="Sending",
        unit="msg",
    )
):
    raw_phone = row.get("nomor")
    nama = row.get("nama")
    nominal = row.get("nominal")

    phone = clean_phone(raw_phone)

    # ==========================================
    # VALIDASI NOMOR
    # ==========================================
    if not phone:
        failed_count += 1

        save_log({
            "datetime": datetime.now(),
            "nama": nama,
            "nomor": raw_phone,
            "nominal": nominal,
            "status": "INVALID_PHONE",
            "response": "Nomor tidak valid",
        })

        tqdm.write(f"❌ INVALID PHONE | {nama} | {raw_phone}")
        continue

    data_map = {}

    for key, value in row.items():

        if str(key).lower() == "nominal":
            value = format_rupiah(value)

        data_map[key] = value

    message = template_message.format_map(data_map)

    payload = {
        "session": SESSION_NAME,
        "chatId": phone,
        "text": message,
    }

    try:
        tqdm.write(
            f"[{index + 1}/{total}] 📤 Mengirim ke {nama} ({phone})"
        )

        max_retry = 3
        response = None
        
        for attempt in range(1, max_retry + 1):
            try:
                response = requests.post(
                    f"{BASE_URL}/sendText",
                    headers={
                        "X-Api-Key": API_KEY,
                        "Accept": "application/json",
                    },
                    json=payload,
                    timeout=30,
                )

                break

            except Exception as e:

                if attempt == max_retry:
                    raise

                tqdm.write(
                    f"⚠️ Retry {attempt}/{max_retry} | {nama}"
                )

                time.sleep(5)
        # ==========================================
        # SUCCESS
        # ==========================================
        if response.ok:
            success_count += 1

            save_log({
                "datetime": datetime.now(),
                "nama": nama,
                "nomor": phone,
                "nominal": nominal,
                "status": "SUCCESS",
                "http_code": response.status_code,
                "response": response.text,
            })

            tqdm.write(
                f"[{index + 1}/{total}] ✅ SUCCESS | "
                f"{nama} | "
                f"Success={success_count} Failed={failed_count}"
            )

        # ==========================================
        # FAILED (HTTP ERROR)
        # ==========================================
        else:
            failed_count += 1

            save_log({
                "datetime": datetime.now(),
                "nama": nama,
                "nomor": phone,
                "nominal": nominal,
                "status": "FAILED",
                "http_code": response.status_code,
                "response": response.text,
            })

            tqdm.write(
                f"[{index + 1}/{total}] ❌ FAILED | {nama} | {phone} | HTTP {response.status_code}"
            )

    # ==========================================
    # ERROR (REQUEST EXCEPTION)
    # ==========================================
    except Exception as e:
        failed_count += 1

        save_log({
            "datetime": datetime.now(),
            "nama": nama,
            "nomor": phone,
            "nominal": nominal,
            "status": "ERROR",
            "response": str(e),
        })

        tqdm.write(
            f"[{index + 1}/{total}] ❌ FAILED | "
            f"{nama} | "
            f"HTTP {response.status_code} | "
            f"Success={success_count} Failed={failed_count}"
        )

    # ==========================================
    # DELAY CONTROL
    # ==========================================
    if index < total - 1:

        # Istirahat setiap 25 pesan
        if (index + 1) % 25 == 0:

            long_break = random.randint(600, 1200)

            next_send = datetime.now() + timedelta(
                seconds=long_break
            )

            tqdm.write(
                f"☕ BREAK {long_break // 60} menit "
                f"| Next Send: {next_send:%H:%M:%S}"
            )

            time.sleep(long_break)

        else:

            delay = random.randint(45, 90)

            next_send = datetime.now() + timedelta(
                seconds=delay
            )

            tqdm.write(
                f"⏳ Delay {delay} detik "
                f"| Next Send: {next_send:%H:%M:%S}"
            )

            time.sleep(delay)

# ==================================================
# SUMMARY
# ==================================================

end_time = datetime.now()
duration = end_time - start_time

print("\n" + "=" * 60)
print("                 BLASTING SELESAI")
print("=" * 60)
print(f"Mulai        : {start_time:%Y-%m-%d %H:%M:%S}")
print(f"Selesai      : {end_time:%Y-%m-%d %H:%M:%S}")
print(f"Durasi       : {duration}")
print(f"Total Data   : {total}")
print(f"Berhasil     : {success_count}")
print(f"Gagal        : {failed_count}")

if total > 0:
    print(
        f"Success Rate : {(success_count / total) * 100:.2f}%"
    )

print(f"Log File     : {get_log_file()}")
print("=" * 60)