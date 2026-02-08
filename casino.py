import random
from database import spend_money, add_money, increment_bets

def play_casino(user_id, currency, bet):
    """Логика казино: шанс на выигрыш 55%, проигрыш 45%"""
    if not spend_money(user_id, currency, bet):
        return False, "❌ Недостаточно средств"
    
    chance = random.random()
    if chance < 0.45:  # проигрыш
        increment_bets(user_id)
        return False, f"😢 Проигрыш {bet} {currency.upper()}"
    else:
        winnings = bet * random.uniform(1.5, 3)  # выигрыш
        add_money(user_id, currency, round(winnings,2))
        increment_bets(user_id)
        return True, f"🎉 Вы выиграли {round(winnings,2)} {currency.upper()}"
