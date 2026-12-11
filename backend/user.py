"""Define users and their role-based dashboard options."""

from abc import ABC, abstractmethod


# User is an abstract parent class for all account types.
class User(ABC):
    role = ""

    # The constructor stores user details in private attributes.
    def __init__(self, full_name, username, password_hash, salt):
        self.__full_name = full_name
        self.__username = username
        self.__password_hash = password_hash
        self.__salt = salt

    # This property gives read-only access to the user's full name.
    @property
    def full_name(self):
        return self.__full_name

    # This property gives read-only access to the username.
    @property
    def username(self):
        return self.__username

    # This property gives read-only access to the password hash.
    @property
    def password_hash(self):
        return self.__password_hash

    # This property gives read-only access to the password salt.
    @property
    def salt(self):
        return self.__salt

    # Child classes must override this method to provide menu items.
    @abstractmethod
    def get_menu_items(self):
        raise NotImplementedError

    # This method converts the user object into a JSON dictionary.
    def to_dict(self):
        data = {}
        data["full_name"] = self.full_name
        data["username"] = self.username
        data["password_hash"] = self.password_hash
        data["salt"] = self.salt
        data["role"] = self.role
        return data

    # This static method creates the correct user class from a dictionary.
    @staticmethod
    def from_dict(data):
        if not isinstance(data, dict):
            raise ValueError("Invalid user data")

        classes = {
            "Admin": Admin,
            "Scorer": Scorer,
            "Viewer": Viewer,
        }
        user_class = classes.get(data.get("role"))
        if user_class is None:
            raise ValueError("Unknown user role")

        full_name = data.get("full_name", "")
        username = data.get("username", "")
        password_hash = data.get("password_hash", "")
        salt = data.get("salt", "")
        return user_class(full_name, username, password_hash, salt)


# Admin inherits from User and provides all administrator menu items.
class Admin(User):
    role = "Admin"

    # This method overrides the parent method with the Admin menu.
    def get_menu_items(self):
        menu = ["Manage Teams"]
        menu.append("Create Match")
        menu.append("Manage Matches")
        menu.append("Score Match")
        menu.append("Live Score")
        menu.append("View Scorecards")
        menu.append("Match History")
        menu.append("Player Stats")
        menu.append("Manage Users")
        return menu


# Scorer inherits from User and provides scorer menu items.
class Scorer(User):
    role = "Scorer"

    # This method overrides the parent method with the Scorer menu.
    def get_menu_items(self):
        menu = ["Manage Teams"]
        menu.append("Create Match")
        menu.append("Score Match")
        menu.append("Live Score")
        menu.append("View Scorecards")
        menu.append("Match History")
        menu.append("Player Stats")
        return menu


# Viewer inherits from User and provides view-only menu items.
class Viewer(User):
    role = "Viewer"

    # This method overrides the parent method with the Viewer menu.
    def get_menu_items(self):
        menu = ["Live Score"]
        menu.append("View Scorecards")
        menu.append("Match History")
        menu.append("Player Stats")
        return menu
