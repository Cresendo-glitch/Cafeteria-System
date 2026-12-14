"""
models.py  -  CLASSES (User, Client, Vendor, MenuItem)

OOP concepts:
  ABSTRACTION    User is an abstract class (cannot be created directly)
  ENCAPSULATION  private attributes (__password_hash, __cart, __price) with properties
  INHERITANCE    Client and Vendor inherit from User
  POLYMORPHISM   get_role() and get_welcome() behave differently for each subclass
"""
from abc import ABC, abstractmethod

from password import PasswordManager


# ======================= USER (parent class) =======================
class User(ABC):
    def __init__(self, user_id, username, full_name, password_hash, salt):
        self.user_id = user_id
        self.username = username
        self.full_name = full_name
        self.__password_hash = password_hash      # private
        self.__salt = salt                        # private

    def check_password(self, password):
        """The only way to use the private hash from outside the class."""
        return PasswordManager.verify(password, self.__password_hash, self.__salt)

    @abstractmethod
    def get_role(self):
        pass

    @abstractmethod
    def get_welcome(self):
        pass


# ======================= CLIENT =======================
class Client(User):
    def __init__(self, user_id, username, full_name, password_hash, salt):
        super().__init__(user_id, username, full_name, password_hash, salt)
        self.__cart = {}          # private: {item_id: [MenuItem, quantity]}

    def get_role(self):
        return "client"

    def get_welcome(self):
        return f"Welcome, {self.full_name}! What would you like to eat?"

    # ---- cart ----
    def add_to_cart(self, item, qty):
        in_cart = self.__cart.get(item.item_id, [item, 0])[1]
        if qty < 1:
            raise ValueError("Quantity must be at least 1.")
        if in_cart + qty > item.stock:
            raise ValueError(f"Only {item.stock} '{item.name}' left in stock.")
        self.__cart[item.item_id] = [item, in_cart + qty]

    def remove_from_cart(self, item_id):
        self.__cart.pop(item_id, None)

    def clear_cart(self):
        self.__cart.clear()

    def get_cart(self):
        return list(self.__cart.values())     # a copy, the real cart stays private

    def cart_total(self):
        return sum(item.price * qty for item, qty in self.__cart.values())


# ======================= VENDOR =======================
class Vendor(User):
    def __init__(self, user_id, username, full_name, password_hash, salt, stall_name):
        super().__init__(user_id, username, full_name, password_hash, salt)
        self.stall_name = stall_name

    def get_role(self):
        return "vendor"

    def get_welcome(self):
        return f"{self.stall_name} - Vendor Dashboard ({self.full_name})"


# ======================= MENU ITEM =======================
class MenuItem:
    def __init__(self, item_id, vendor_id, name, price, stock, stall_name=""):
        self.item_id = item_id
        self.vendor_id = vendor_id
        self.name = name
        self.price = price          # uses the setter below (validation)
        self.stock = stock
        self.stall_name = stall_name

    @property
    def price(self):
        return self.__price

    @price.setter
    def price(self, value):
        try:
            value = float(value)
        except ValueError:
            raise ValueError("Price must be a number.")
        if value <= 0:
            raise ValueError("Price must be greater than zero.")
        self.__price = value

    @property
    def stock(self):
        return self.__stock

    @stock.setter
    def stock(self, value):
        try:
            value = int(value)
        except ValueError:
            raise ValueError("Stock must be a whole number.")
        if value < 0:
            raise ValueError("Stock cannot be negative.")
        self.__stock = value


def make_user(row):
    """Creates a Client or Vendor object from a database row."""
    data = (row["id"], row["username"], row["full_name"], row["password_hash"], row["salt"])
    if row["role"] == "vendor":
        return Vendor(*data, row["stall_name"])
    return Client(*data)
