

# ==================================================
# HELPER
# ==================================================

def format_rupiah(amount):
    try:
        amount = int(float(str(amount).replace(",", "")))
        return f"Rp {amount:,.0f}".replace(",", ".")
    except Exception:
        return str(amount)
