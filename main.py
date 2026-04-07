from auth import verify_pin
from accounts import account_exists
from operations import (
    change_pin,
    check_balance,
    deposit,
    export_mini_statement_to_file,
    fast_cash,
    show_atm_cash_inventory,
    show_mini_statement,
    transfer_money,
    withdraw,
)


def get_menu_choice(valid_choices):
    valid_display = ", ".join(sorted(valid_choices))
    while True:
        choice = input(f"Choose ({valid_display}): ").strip()

        if not choice:
            print(f"Choice cannot be empty. Enter one of: {valid_display}.")
            continue

        if not choice.isdigit():
            print("Invalid input. Please use numbers only.")
            continue

        if choice not in valid_choices:
            print(f"Invalid option. Please choose one of: {valid_display}.")
            continue

        return choice


def main():
    print("=== ATM ===")
    while True:
        card_no = input("\nEnter card number (or type 0 to exit): ").strip()
        if card_no == "0":
            print("Goodbye")
            break

        if not card_no:
            print("Card number cannot be empty")
            continue

        if not card_no.isdigit():
            print("Card number must contain only digits")
            continue

        if not account_exists(card_no):
            print("Invalid card")
            continue

        if not verify_pin(card_no):
            continue

        while True:
            print("\n1. Balance")
            print("2. Deposit")
            print("3. Withdraw")
            print("4. Fast Cash")
            print("5. Mini Statement")
            print("6. Mini Statement To File")
            print("7. Transfer Money")
            print("8. Change PIN")
            print("9. ATM Cash Inventory")
            print("10. Logout")
            print("11. Exit ATM")

            choice = get_menu_choice(
                {"1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11"}
            )
            if choice == "1":
                check_balance(card_no)
            elif choice == "2":
                deposit(card_no)
            elif choice == "3":
                withdraw(card_no)
            elif choice == "4":
                fast_cash(card_no)
            elif choice == "5":
                show_mini_statement(card_no)
            elif choice == "6":
                export_mini_statement_to_file(card_no)
            elif choice == "7":
                transfer_money(card_no)
            elif choice == "8":
                change_pin(card_no)
            elif choice == "9":
                show_atm_cash_inventory()
            elif choice == "10":
                print("Logged out")
                break
            elif choice == "11":
                print("Goodbye")
                return


if __name__ == "__main__":
    main()
