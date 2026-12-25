
import json
import os

USERS_FILE = "users.json"
FEES_FILE = "fees.json"


def load_data(filename):
    if not os.path.exists(filename):
        return []

    try:
        with open(filename, "r") as file:
            return json.load(file)
    except (json.JSONDecodeError, FileNotFoundError):
        return []


def save_data(filename, data):
    with open(filename, "w") as file:
        json.dump(data, file, indent=4)


def load_users():
    return load_data(USERS_FILE)


def save_users(users):
    save_data(USERS_FILE, users)


def load_fees():
    return load_data(FEES_FILE)


def save_fees(fees):
    save_data(FEES_FILE, fees)
