from accounts import get_account, update_account

MAX_PIN_ATTEMPTS = 3


def verify_pin(card_no):
    account = get_account(card_no)
    if not account:
        return False

    if account.get("is_locked", False):
        print("Account is locked. Please contact bank support.\n")
        return False

    attempts_left = MAX_PIN_ATTEMPTS
    while attempts_left > 0:
        entered = input("Enter PIN: ").strip()
        if not entered.isdigit():
            print("Invalid input")
            continue

        if account["pin"] == int(entered):
            account["failed_pin_attempts"] = 0
            update_account(card_no, account)
            print("PIN verified\n")
            return True

        attempts_left -= 1
        stored_failures = int(account.get("failed_pin_attempts", 0)) + 1
        account["failed_pin_attempts"] = stored_failures

        if stored_failures >= MAX_PIN_ATTEMPTS:
            account["is_locked"] = True
            update_account(card_no, account)
            print("Account locked due to repeated wrong PIN attempts.\n")
            return False

        update_account(card_no, account)
        print(f"Wrong PIN. Attempts left in this session: {attempts_left}")

    print("Session blocked\n")
    return False
