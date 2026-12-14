"""
password.py  -  PASSWORD MODULE
Hashes, verifies and checks the strength of passwords.
Plain passwords are never saved in the database.
"""
import hashlib
import os
import re


class PasswordManager:
    __ITERATIONS = 100_000          # private: hidden implementation detail (ENCAPSULATION)

    @staticmethod
    def hash_password(password, salt=None):
        """Returns (hash, salt). A random salt is made if none is given."""
        if salt is None:
            salt = os.urandom(16).hex()
        hashed = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt),
                                     PasswordManager.__ITERATIONS).hex()
        return hashed, salt

    @staticmethod
    def verify(password, stored_hash, salt):
        hashed, _ = PasswordManager.hash_password(password, salt)
        return hashed == stored_hash

    @staticmethod
    def check_strength(password):
        """Returns an error message, or None if the password is strong enough."""
        if len(password) < 8:
            return "Password must be at least 8 characters."
        if not re.search(r"[A-Z]", password):
            return "Password needs an uppercase letter."
        if not re.search(r"[a-z]", password):
            return "Password needs a lowercase letter."
        if not re.search(r"\d", password):
            return "Password needs a number."
        return None
