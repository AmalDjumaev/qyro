from database import add_money

ADMIN_IDS = [123456789]  # твой Telegram ID

def admin_add(user_id, currency, amount, admin_id):
    """Начисление валюты админом"""
    if admin_id not in ADMIN_IDS:
        return False
    add_money(user_id, currency, amount)
    return True
