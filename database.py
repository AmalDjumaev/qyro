# database.py - хранение данных для Qyro Game BOT
import sqlite3
from datetime import datetime, timedelta

# ====================== Подключение к базе ======================
conn = sqlite3.connect("qyro_game.db", check_same_thread=False)
c = conn.cursor()

# ====================== Таблицы ================================
# Пользователи
c.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    username TEXT,
    usd REAL DEFAULT 0,
    eur REAL DEFAULT 0,
    gold REAL DEFAULT 0,
    total_bets INTEGER DEFAULT 0,
    last_daily TEXT
)
""")
# Таблица пользователей
c.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    username TEXT,
    usd REAL DEFAULT 0,
    eur REAL DEFAULT 0,
    gold REAL DEFAULT 0,
    total_bets INTEGER DEFAULT 0
)
""")
conn.commit()

# Добавляем колонку last_daily, если её нет
try:
    c.execute("ALTER TABLE users ADD COLUMN last_daily TEXT")
    conn.commit()
except sqlite3.OperationalError:
    pass

# Предметы и кейсы
c.execute("""
CREATE TABLE IF NOT EXISTS items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    item_name TEXT,
    quantity INTEGER DEFAULT 1
)
""")

conn.commit()

# ====================== Функции ================================

def add_user(user_id, username):
    """
    Добавление нового игрока с стартовым балансом.
    Если пользователь уже есть — не трогаем баланс.
    """
    start_usd = 100     # стартовый доллар
    start_eur = 50      # стартовый евро
    start_gold = 0.1    # стартовое золото

    c.execute("SELECT * FROM users WHERE user_id=?", (user_id,))
    if c.fetchone() is None:
        # Новый игрок
        c.execute(
            "INSERT INTO users (user_id, username, usd, eur, gold, last_daily) VALUES (?, ?, ?, ?, ?, ?)",
            (user_id, username, start_usd, start_eur, start_gold, None)
        )
        conn.commit()

def get_balance(user_id):
    """Получение баланса игрока"""
    c.execute("SELECT usd, eur, gold FROM users WHERE user_id=?", (user_id,))
    return c.fetchone() or (0, 0, 0)

def add_money(user_id, currency, amount):
    """Начисление валюты игроку"""
    if currency not in ["usd","eur","gold"]:
        return False
    c.execute(f"UPDATE users SET {currency} = {currency} + ? WHERE user_id=?", (amount, user_id))
    conn.commit()
    return True

def spend_money(user_id, currency, amount):
    """Снять валюту у игрока. Возвращает False если недостаточно"""
    c.execute(f"SELECT {currency} FROM users WHERE user_id=?", (user_id,))
    balance = c.fetchone()[0]
    if balance < amount:
        return False
    c.execute(f"UPDATE users SET {currency} = {currency} - ? WHERE user_id=?", (amount, user_id))
    conn.commit()
    return True

def add_item(user_id, item_name, quantity=1):
    """Добавление предмета игроку"""
    c.execute("INSERT INTO items (user_id, item_name, quantity) VALUES (?, ?, ?)", (user_id, item_name, quantity))
    conn.commit()

def get_items(user_id):
    """Получить все предметы игрока"""
    c.execute("SELECT item_name, quantity FROM items WHERE user_id=?", (user_id,))
    return c.fetchall()

def increment_bets(user_id):
    """Увеличить счетчик ставок (для рейтинга)"""
    c.execute("UPDATE users SET total_bets = total_bets + 1 WHERE user_id=?", (user_id,))
    conn.commit()

def get_leaderboard():
    """Топ игроков по сумме всех валют"""
    c.execute("SELECT username, usd+eur+gold AS total FROM users ORDER BY total DESC LIMIT 10")
    return c.fetchall()

# ====================== Ежедневный бонус =======================

def give_daily_bonus(user_id):
    """
    Начисление ежедневного бонуса $100
    Можно брать 1 раз в 24 часа
    """
    c.execute("SELECT last_daily FROM users WHERE user_id=?", (user_id,))
    row = c.fetchone()
    if row is None:
        return False, "❌ Пользователь не найден"
    
    last_daily = row[0]
    now = datetime.now()

    if last_daily is not None:
        last_time = datetime.fromisoformat(last_daily)
        if now - last_time < timedelta(hours=24):
            remaining = timedelta(hours=24) - (now - last_time)
            hours, remainder = divmod(remaining.seconds, 3600)
            minutes = remainder // 60
            return False, f"⏳ Бонус уже взят! Следующий через {hours}ч {minutes}м"

    # Начисляем бонус
    add_money(user_id, "usd", 100)
    # Обновляем дату последнего бонуса
    c.execute("UPDATE users SET last_daily=? WHERE user_id=?", (now.isoformat(), user_id))
    conn.commit()
    return True, "💵 Ежедневный бонус $100 начислен!"
