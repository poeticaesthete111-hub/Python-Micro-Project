from storage import load_accounts, save_accounts


def get_account(card_no):
    accounts = load_accounts()
    return accounts.get(str(card_no))


def update_account(card_no, data):
    accounts = load_accounts()
    accounts[str(card_no)] = data
    save_accounts(accounts)


def account_exists(card_no):
    accounts = load_accounts()
    return str(card_no) in accounts
