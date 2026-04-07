import os
from datetime import datetime

from accounts import get_account, update_account
from storage import load_accounts, load_atm_state, save_accounts, save_atm_state

DAILY_WITHDRAW_LIMIT = 20000.0

def today_str():
    return datetime.now().strftime("%Y-%m-%d")


def timestamp_str():
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def format_money(amount):
    return f"Rs.{float(amount):.2f}"


def ensure_account_state(acc):
    if not isinstance(acc.get("history"), list):
        acc["history"] = []

    if acc.get("daily_withdraw_date") != today_str():
        acc["daily_withdraw_date"] = today_str()
        acc["daily_withdraw_total"] = 0.0

    if "daily_withdraw_total" not in acc:
        acc["daily_withdraw_total"] = 0.0

    if "failed_pin_attempts" not in acc:
        acc["failed_pin_attempts"] = 0

    if "is_locked" not in acc:
        acc["is_locked"] = False


def record_transaction(acc, txn_type, amount=0.0, note=""):
    ensure_account_state(acc)
    acc["history"].append(
        {
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "type": txn_type,
            "amount": float(amount),
            "balance": float(acc["balance"]),
            "note": note,
        }
    )
    acc["history"] = acc["history"][-20:]


def ask_receipt_and_save(card_no, title, lines):
    choice = input("Print receipt to file? (y/n): ").strip().lower()
    if choice != "y":
        return

    receipts_dir = os.path.join(os.path.dirname(__file__), "receipts")
    os.makedirs(receipts_dir, exist_ok=True)
    path = os.path.join(receipts_dir, f"receipt_{card_no}_{timestamp_str()}.txt")

    with open(path, "w", encoding="utf-8") as f:
        f.write("ATM RECEIPT\n")
        f.write(f"Type: {title}\n")
        f.write(f"Card: {card_no}\n")
        f.write(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("-" * 35 + "\n")
        for line in lines:
            f.write(f"{line}\n")

    print(f"Receipt saved: {path}\n")


def load_account_for_ops(card_no):
    acc = get_account(card_no)
    if not acc:
        print("Account not found\n")
        return None

    ensure_account_state(acc)
    return acc


def validate_cash_amount(prompt):
    raw = input(prompt).strip()
    try:
        amount = float(raw)
    except ValueError:
        print("Invalid input\n")
        return None

    if amount <= 0:
        print("Invalid amount\n")
        return None

    return amount


def can_withdraw(acc, amount):
    ensure_account_state(acc)

    if amount > acc["balance"]:
        return False, "Insufficient funds"

    used = float(acc.get("daily_withdraw_total", 0.0))
    remaining_limit = DAILY_WITHDRAW_LIMIT - used
    if amount > remaining_limit:
        return False, (
            f"Daily withdraw limit exceeded. Remaining limit: {format_money(max(0.0, remaining_limit))}"
        )

    state = load_atm_state()
    atm_cash = float(state.get("cash", 0.0))
    if amount > atm_cash:
        return False, f"ATM has insufficient cash. Available: {format_money(atm_cash)}"

    return True, ""


def apply_withdraw_side_effects(acc, amount):
    acc["balance"] -= amount
    acc["daily_withdraw_total"] = float(acc.get("daily_withdraw_total", 0.0)) + amount

    state = load_atm_state()
    state["cash"] = float(state.get("cash", 0.0)) - amount
    save_atm_state(state)


def check_balance(card_no):
    acc = load_account_for_ops(card_no)
    if not acc:
        return

    update_account(card_no, acc)
    print(f"Balance: {format_money(acc['balance'])}")
    print(
        f"Daily Withdraw Used: {format_money(acc['daily_withdraw_total'])} / {format_money(DAILY_WITHDRAW_LIMIT)}\n"
    )


def show_atm_cash_inventory():
    state = load_atm_state()
    print(f"ATM Cash Available: {format_money(state.get('cash', 0.0))}\n")


def deposit(card_no):
    acc = load_account_for_ops(card_no)
    if not acc:
        return

    amount = validate_cash_amount("Enter amount: Rs.")
    if amount is None:
        return

    acc["balance"] += amount
    record_transaction(acc, "DEPOSIT", amount)
    update_account(card_no, acc)

    state = load_atm_state()
    state["cash"] = float(state.get("cash", 0.0)) + amount
    save_atm_state(state)

    print(f"Deposited {format_money(amount)}")
    print(f"New Balance: {format_money(acc['balance'])}\n")

    ask_receipt_and_save(
        card_no,
        "DEPOSIT",
        [
            f"Amount: {format_money(amount)}",
            f"New Balance: {format_money(acc['balance'])}",
        ],
    )


def withdraw(card_no):
    acc = load_account_for_ops(card_no)
    if not acc:
        return

    amount = validate_cash_amount("Enter amount: Rs.")
    if amount is None:
        return

    allowed, message = can_withdraw(acc, amount)
    if not allowed:
        print(f"{message}\n")
        return

    apply_withdraw_side_effects(acc, amount)
    record_transaction(acc, "WITHDRAW", amount)
    update_account(card_no, acc)

    print(f"Withdrawn {format_money(amount)}")
    print(f"Remaining Balance: {format_money(acc['balance'])}\n")

    ask_receipt_and_save(
        card_no,
        "WITHDRAW",
        [
            f"Amount: {format_money(amount)}",
            f"Remaining Balance: {format_money(acc['balance'])}",
            f"Daily Withdraw Used: {format_money(acc['daily_withdraw_total'])}",
        ],
    )


def fast_cash(card_no):
    acc = load_account_for_ops(card_no)
    if not acc:
        return

    options = {"1": 500.0, "2": 1000.0, "3": 2000.0, "4": 5000.0}

    print("\nFast Cash")
    print("1. Rs.500")
    print("2. Rs.1000")
    print("3. Rs.2000")
    print("4. Rs.5000")

    choice = input("Choose option (1-4): ").strip()
    if choice not in options:
        print("Invalid fast cash option\n")
        return

    amount = options[choice]
    allowed, message = can_withdraw(acc, amount)
    if not allowed:
        print(f"{message}\n")
        return

    apply_withdraw_side_effects(acc, amount)
    record_transaction(acc, "FAST_CASH", amount, note=f"Option {choice}")
    update_account(card_no, acc)

    print(f"Collected {format_money(amount)}")
    print(f"Remaining Balance: {format_money(acc['balance'])}\n")

    ask_receipt_and_save(
        card_no,
        "FAST CASH",
        [
            f"Amount: {format_money(amount)}",
            f"Remaining Balance: {format_money(acc['balance'])}",
            f"Daily Withdraw Used: {format_money(acc['daily_withdraw_total'])}",
        ],
    )


def transfer_money(card_no):
    accounts = load_accounts()
    sender = accounts.get(str(card_no))
    if not sender:
        print("Account not found\n")
        return

    ensure_account_state(sender)

    target_card = input("Enter target card number: ").strip()
    if not target_card.isdigit():
        print("Target card number must contain only digits\n")
        return

    if target_card == str(card_no):
        print("Cannot transfer to the same account\n")
        return

    receiver = accounts.get(target_card)
    if not receiver:
        print("Target account not found\n")
        return

    ensure_account_state(receiver)

    amount = validate_cash_amount("Enter transfer amount: Rs.")
    if amount is None:
        return

    if amount > sender["balance"]:
        print("Insufficient funds\n")
        return

    sender["balance"] -= amount
    receiver["balance"] += amount

    record_transaction(sender, "TRANSFER_OUT", amount, note=f"To {target_card}")
    record_transaction(receiver, "TRANSFER_IN", amount, note=f"From {card_no}")

    accounts[str(card_no)] = sender
    accounts[target_card] = receiver
    save_accounts(accounts)

    print(f"Transferred {format_money(amount)} to {target_card}")
    print(f"Your New Balance: {format_money(sender['balance'])}\n")

    ask_receipt_and_save(
        card_no,
        "TRANSFER",
        [
            f"To: {target_card}",
            f"Amount: {format_money(amount)}",
            f"Remaining Balance: {format_money(sender['balance'])}",
        ],
    )


def show_mini_statement(card_no):
    acc = load_account_for_ops(card_no)
    if not acc:
        return

    history = acc.get("history", [])
    if not history:
        print("No recent transactions\n")
        return

    print("\nMini Statement (Last 5)")
    for txn in history[-5:]:
        note = f" | {txn['note']}" if txn.get("note") else ""
        print(
            f"{txn['time']} | {txn['type']} | {format_money(txn['amount'])} | "
            f"Bal: {format_money(txn['balance'])}{note}"
        )
    print("")


def export_mini_statement_to_file(card_no):
    acc = load_account_for_ops(card_no)
    if not acc:
        return

    history = acc.get("history", [])
    if not history:
        print("No recent transactions\n")
        return

    statements_dir = os.path.join(os.path.dirname(__file__), "statements")
    os.makedirs(statements_dir, exist_ok=True)

    path = os.path.join(statements_dir, f"mini_statement_{card_no}_{timestamp_str()}.txt")

    with open(path, "w", encoding="utf-8") as f:
        f.write("MINI STATEMENT (Last 5)\n")
        f.write(f"Card: {card_no}\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("-" * 55 + "\n")
        for txn in history[-5:]:
            note = f" | {txn['note']}" if txn.get("note") else ""
            f.write(
                f"{txn['time']} | {txn['type']} | {format_money(txn['amount'])} | "
                f"Bal: {format_money(txn['balance'])}{note}\n"
            )

    print(f"Mini statement saved: {path}\n")


def change_pin(card_no):
    acc = load_account_for_ops(card_no)
    if not acc:
        return

    current_pin = input("Enter current PIN: ").strip()
    if not current_pin.isdigit() or int(current_pin) != acc["pin"]:
        print("Current PIN is incorrect\n")
        return

    new_pin = input("Enter new 4-digit PIN: ").strip()
    confirm_pin = input("Confirm new PIN: ").strip()

    if not (new_pin.isdigit() and len(new_pin) == 4):
        print("New PIN must be exactly 4 digits\n")
        return

    if new_pin != confirm_pin:
        print("PIN confirmation mismatch\n")
        return

    if int(new_pin) == acc["pin"]:
        print("New PIN cannot be same as current PIN\n")
        return

    acc["pin"] = int(new_pin)
    record_transaction(acc, "PIN_CHANGE", 0.0)
    update_account(card_no, acc)
    print("PIN changed successfully\n")

