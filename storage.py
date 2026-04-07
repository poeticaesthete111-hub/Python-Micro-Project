import json
import os

FILE_PATH = "data.json"
ATM_STATE_PATH = "atm_state.json"


def load_accounts():
    try:
        with open(FILE_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data
            
    except FileNotFoundError:
        return {}
    except json.JSONDecodeError:
        return {}


def save_accounts(accounts):
    with open(FILE_PATH, "w", encoding="utf-8") as f:
        json.dump(accounts, f, indent=4)


f = """{
    "time": "2026-03-31 00:57:03",
    "type": "FAST_CASH",
    "amount": 5000.0,
    "balance": 115679.0,
    "note": "Option 4"
}"""

data = json.loads(f)  
print(data)

def load_atm_state():
    default_state = {"cash": 500000.0}

    try:
        with open(ATM_STATE_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
            if not isinstance(data, dict):
                return default_state

            cash = data.get("cash", default_state["cash"])
            try:
                cash = float(cash)
            except (TypeError, ValueError):
                cash = default_state["cash"]

            return {"cash": max(0.0, cash)}
    except FileNotFoundError:
        return default_state
    except json.JSONDecodeError:
        return default_state


def save_atm_state(state):
    cash = state.get("cash", 0.0)
    try:
        cash = float(cash)
    except (TypeError, ValueError):
        cash = 0.0

    with open(ATM_STATE_PATH, "w", encoding="utf-8") as f:
        json.dump({"cash": max(0.0, cash)}, f, indent=4)
