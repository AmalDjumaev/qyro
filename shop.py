from database import spend_money, add_item

SHOP_ITEMS = {
    "дом": {"currency": "usd", "price": 100},
    "машина": {"currency": "eur", "price": 50},
    "телефон": {"currency": "usd", "price": 20},
    "кейс": {"currency": "gold", "price": 1}
}

def buy_item(user_id, item_name):
    """Покупка предмета"""
    if item_name not in SHOP_ITEMS:
        return False, "❌ Нет такого предмета"
    info = SHOP_ITEMS[item_name]
    if not spend_money(user_id, info["currency"], info["price"]):
        return False, f"❌ Недостаточно {info['currency'].upper()}"
    add_item(user_id, item_name)
    return True, f"✅ Вы купили {item_name} за {info['price']} {info['currency'].upper()}"
