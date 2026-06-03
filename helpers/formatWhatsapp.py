import re

def clean_phone(number: str):
    """
    Convert nomor Indonesia ke format WhatsApp: 628xxxx@c.us
    """
    if not number:
        return None

    number = str(number).strip()
    number = re.sub(r"[^\d+]", "", number)

    if number.startswith("+"):
        number = number[1:]

    if number.startswith("0"):
        number = "62" + number[1:]

    if not number.startswith("62"):
        return None

    if len(number) < 10 or len(number) > 15:
        return None

    return number + "@c.us"