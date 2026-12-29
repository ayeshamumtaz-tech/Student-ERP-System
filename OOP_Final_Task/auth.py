
import hashlib
from storage import load_users, save_users


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def register_user(name, email, password, confirm_password):

    if not name or not email or not password or not confirm_password:
        return False, "All fields are required!"

    if "@" not in email or "." not in email:
        return False, "Enter a valid email!"

    if len(password) < 6:
        return False, "Password must be at least 6 characters!"

    if password != confirm_password:
        return False, "Passwords do not match!"

    users = load_users()

    for user in users:
        if user["email"].lower() == email.lower():
            return False, "Email already registered!"

    new_user = {
        "name": name,
        "email": email,
        "password": hash_password(password)
    }

    users.append(new_user)
    save_users(users)

    return True, "Registration successful!"


def login_user(email, password):

    users = load_users()

    for user in users:
        if user["email"].lower() == email.lower():
            if user["password"] == hash_password(password):
                return True, user["name"]

    return False, "Invalid email or password!"
