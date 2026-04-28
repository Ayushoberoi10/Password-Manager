from cryptography.fernet import Fernet
import os

class EncryptionManager:
    def __init__(self, key_file="vault.key"):
        self.key_file = key_file
        self.key = self.load_or_create_key()
        self.fernet = Fernet(self.key)
    
    def load_or_create_key(self):
        """Load existing key or create a new one"""
        if os.path.exists(self.key_file):
            with open(self.key_file, "rb") as file:
                return file.read()
        else:
            key = Fernet.generate_key()
            with open(self.key_file, "wb") as file:
                file.write(key)
            return key
    
    def encrypt_password(self, password):
        """Encrypt a password"""
        if not password:
            return ""
        return self.fernet.encrypt(password.encode()).decode()
    
    def decrypt_password(self, encrypted_password):
        """Decrypt a password"""
        if not encrypted_password:
            return ""
        return self.fernet.decrypt(encrypted_password.encode()).decode()