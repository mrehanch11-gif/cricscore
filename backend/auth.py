"""Validate accounts and handle registration and login."""

import hashlib
import re
import secrets

from .storage import Storage
from .user import Admin, Scorer, User, Viewer


# AuthManager handles name, password, role, registration, and login checks.
class AuthManager:
    # The constructor creates or receives a Storage object privately.
    def __init__(self, storage=None):
        if storage is None:
            self.__storage = Storage()
        else:
            self.__storage = storage

    # This property gives read-only access to the private Storage object.
    @property
    def storage(self):
        return self.__storage

    # This method checks whether a full name has a valid format.
    def validate_name(self, full_name):
        if not isinstance(full_name, str):
            return False, "Name must be 3-30 letters and spaces."
        if not re.fullmatch(r"[A-Za-z ]{3,30}", full_name):
            return False, "Name must be 3-30 letters and spaces."
        return True, ""

    # This method checks the username format and whether it already exists.
    def validate_username(self, username):
        if not isinstance(username, str):
            return False, "Username must be 4-15 characters, start with a letter, and use only letters, numbers, or underscores."
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{3,14}", username):
            return False, "Username must be 4-15 characters, start with a letter, and use only letters, numbers, or underscores."
        if username.isdigit():
            return False, "Username cannot contain only numbers."

        users = self.storage.load("users.json")
        if not isinstance(users, list):
            users = []

        for user in users:
            if not isinstance(user, dict):
                continue
            saved_username = user.get("username", "")
            if str(saved_username).lower() == username.lower():
                return False, "Username already exists."
        return True, ""

    # This method checks whether a password is long enough and has a number.
    def validate_password(self, password):
        if not isinstance(password, str):
            return False, "Password must be at least 8 characters and include a letter and a number."
        if len(password) < 8:
            return False, "Password must be at least 8 characters and include a letter and a number."
        if not re.search(r"[A-Za-z]", password):
            return False, "Password must be at least 8 characters and include a letter and a number."
        if not re.search(r"[0-9]", password):
            return False, "Password must be at least 8 characters and include a letter and a number."
        return True, ""

    # This method checks whether the role code matches the role code file.
    def validate_role_code(self, role, code):
        codes = self.storage.load("role_codes.json")
        if not isinstance(codes, dict):
            return False, "Invalid role code."
        if role not in codes:
            return False, "Invalid role code."
        if str(codes[role]) != str(code):
            return False, "Invalid role code."
        return True, ""

    # This method validates registration data and saves a new user.
    def register(self, full_name, username, role, role_code, password, confirm_password):
        valid, message = self.validate_name(full_name)
        if not valid:
            return False, message

        valid, message = self.validate_username(username)
        if not valid:
            return False, message

        valid, message = self.validate_password(password)
        if not valid:
            return False, message

        if role != "Viewer":
            valid, message = self.validate_role_code(role, role_code)
            if not valid:
                return False, message

        if password != confirm_password:
            return False, "Passwords do not match."

        classes = {
            "Admin": Admin,
            "Scorer": Scorer,
            "Viewer": Viewer,
        }
        user_class = classes.get(role)
        if user_class is None:
            return False, "Invalid role."

        salt = secrets.token_hex(16)
        password_hash = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), salt.encode("utf-8"), 100000
        ).hex()

        users = self.storage.load("users.json")
        if not isinstance(users, list):
            users = []

        new_user = user_class(full_name, username, password_hash, salt)
        user_data = new_user.to_dict()
        user_data["hash_type"] = "pbkdf2_sha256"
        users.append(user_data)
        self.storage.save("users.json", users)
        return True, ""

    # This method adds an account without checking a role code.
    def admin_add_user(self, full_name, username, role, password):
        valid, message = self.validate_name(full_name)
        if not valid:
            return False, message
        valid, message = self.validate_username(username)
        if not valid:
            return False, message
        valid, message = self.validate_password(password)
        if not valid:
            return False, message

        classes = {"Admin": Admin, "Scorer": Scorer, "Viewer": Viewer}
        user_class = classes.get(role)
        if user_class is None:
            return False, "Invalid role."

        salt = secrets.token_hex(16)
        password_hash = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), salt.encode("utf-8"), 100000
        ).hex()
        users = self.storage.load("users.json")
        if not isinstance(users, list):
            users = []
        new_user = user_class(full_name, username, password_hash, salt)
        user_data = new_user.to_dict()
        user_data["hash_type"] = "pbkdf2_sha256"
        users.append(user_data)
        self.storage.save("users.json", users)
        return True, ""

    # This method checks a username and password and returns a User object.
    def login(self, username, password):
        users = self.storage.load("users.json")
        if not isinstance(users, list):
            return "Invalid username or password."

        for record in users:
            if not isinstance(record, dict):
                continue

            saved_username = record.get("username", "")
            if str(saved_username).lower() != str(username).lower():
                continue

            salt = record.get("salt", "")
            password_text = str(password)
            hash_type = record.get("hash_type", "sha256")
            if hash_type == "pbkdf2_sha256":
                password_hash = hashlib.pbkdf2_hmac(
                    "sha256", password_text.encode("utf-8"), salt.encode("utf-8"), 100000
                ).hex()
            elif hash_type == "sha256":
                password_hash = hashlib.sha256((salt + password_text).encode("utf-8")).hexdigest()
            else:
                break
            saved_hash = record.get("password_hash", "")

            if not secrets.compare_digest(password_hash, saved_hash):
                break

            try:
                return User.from_dict(record)
            except (ValueError, TypeError):
                break

        return "Invalid username or password."

    # This method returns user records without password secrets.
    def get_all_users(self):
        records = self.storage.load("users.json")
        users = []
        if not isinstance(records, list):
            return users
        for record in records:
            if not isinstance(record, dict):
                continue
            user = {}
            for key, value in record.items():
                if key not in ("password_hash", "salt"):
                    user[key] = value
            users.append(user)
        return users

    # This method deletes a user by username.
    def delete_user(self, username):
        records = self.storage.load("users.json")
        if not isinstance(records, list):
            return False
        kept_users = []
        deleted = False
        for record in records:
            if isinstance(record, dict) and str(record.get("username", "")).lower() == str(username).lower():
                deleted = True
            else:
                kept_users.append(record)
        if deleted:
            self.storage.save("users.json", kept_users)
        return deleted
