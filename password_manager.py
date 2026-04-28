import json
import os
from encryption import EncryptionManager
from datetime import datetime
import random
import string

class PasswordManager:
    def __init__(self, data_file="passwords.json"):
        self.data_file = data_file
        self.encryption = EncryptionManager()
        self.master_password_hash = None
        self.load_master_password()
    
    def load_master_password(self):
        """Load master password hash from file"""
        master_file = "master.hash"
        if os.path.exists(master_file):
            with open(master_file, "r") as file:
                self.master_password_hash = file.read().strip()
    
    def save_master_password(self, password):
        """Save master password"""
        master_file = "master.hash"
        with open(master_file, "w") as file:
            file.write(password)
        self.master_password_hash = password
    
    def verify_master_password(self, password):
        """Verify master password"""
        return password == self.master_password_hash
    
    def is_first_time(self):
        """Check if this is first time running the app"""
        return self.master_password_hash is None
    
    def load_passwords(self):
        """Load passwords from JSON file"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "r") as file:
                    return json.load(file)
            except:
                return {}
        return {}
    
    def save_passwords(self, data):
        """Save passwords to JSON file"""
        with open(self.data_file, "w") as file:
            json.dump(data, file, indent=4)
    
    def add_password(self, site, username, password, category="General", notes=""):
        """Add a new password entry"""
        data = self.load_passwords()
        
        if site in data:
            return False, "Site already exists!"
        
        encrypted_password = self.encryption.encrypt_password(password)
        
        data[site] = {
            "username": username,
            "password": encrypted_password,
            "category": category,
            "notes": notes,
            "created_at": self.get_timestamp()
        }
        
        self.save_passwords(data)
        return True, "Password added successfully!"
    
    def update_password(self, site, username=None, password=None, category=None, notes=None):
        """Update an existing password entry"""
        data = self.load_passwords()
        
        if site not in data:
            return False, "Site not found!"
        
        if username:
            data[site]["username"] = username
        
        if password:
            data[site]["password"] = self.encryption.encrypt_password(password)
        
        if category:
            data[site]["category"] = category
        
        if notes:
            data[site]["notes"] = notes
        
        data[site]["updated_at"] = self.get_timestamp()
        self.save_passwords(data)
        return True, "Password updated successfully!"
    
    def get_password(self, site):
        """Retrieve and decrypt a password"""
        data = self.load_passwords()
        
        if site not in data:
            return None
        
        info = data[site].copy()
        info["password"] = self.encryption.decrypt_password(info["password"])
        return info
    
    def get_all_passwords(self):
        """Get all passwords (decrypted)"""
        data = self.load_passwords()
        decrypted_data = {}
        
        for site, info in data.items():
            decrypted_data[site] = {
                "username": info["username"],
                "password": self.encryption.decrypt_password(info["password"]),
                "category": info.get("category", "General"),
                "notes": info.get("notes", ""),
                "created_at": info.get("created_at", "Unknown"),
                "updated_at": info.get("updated_at", "Never")
            }
        
        return decrypted_data
    
    def delete_password(self, site):
        """Delete a password entry"""
        data = self.load_passwords()
        
        if site not in data:
            return False, "Site not found!"
        
        del data[site]
        self.save_passwords(data)
        return True, "Password deleted successfully!"
    
    def search_passwords(self, search_term):
        """Search for sites containing search term"""
        data = self.load_passwords()
        results = []
        
        search_term = search_term.lower()
        for site, info in data.items():
            if (search_term in site.lower() or 
                search_term in info.get("username", "").lower() or
                search_term in info.get("category", "").lower()):
                results.append({
                    "site": site,
                    "username": info["username"],
                    "category": info.get("category", "General")
                })
        
        return results
    
    def get_timestamp(self):
        """Get current timestamp"""
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def export_passwords(self, filename="passwords_export.json"):
        """Export all passwords to a file (decrypted)"""
        data = self.get_all_passwords()
        
        with open(filename, "w") as file:
            json.dump(data, file, indent=4)
        
        return f"Passwords exported to {filename}"
    
    def change_master_password(self, old_password, new_password):
        """Change master password"""
        if not self.verify_master_password(old_password):
            return False, "Incorrect current password"
        
        self.save_master_password(new_password)
        return True, "Master password changed successfully!"
    
    def get_statistics(self):
        """Get statistics about stored passwords"""
        data = self.load_passwords()
        
        total_passwords = len(data)
        weak_passwords = 0
        categories = {}
        
        for site, info in data.items():
            # Check for weak passwords
            password = self.encryption.decrypt_password(info["password"])
            if len(password) < 8 or password.lower() in ["password", "123456", "password123"]:
                weak_passwords += 1
            
            # Count categories
            category = info.get("category", "General")
            categories[category] = categories.get(category, 0) + 1
        
        return {
            "total": total_passwords,
            "weak": weak_passwords,
            "strong": total_passwords - weak_passwords,
            "categories": categories
        }
    
    @staticmethod
    def generate_password(length=16, use_uppercase=True, use_lowercase=True, 
                          use_digits=True, use_symbols=True):
        """Generate a strong random password"""
        characters = ""
        if use_uppercase:
            characters += string.ascii_uppercase
        if use_lowercase:
            characters += string.ascii_lowercase
        if use_digits:
            characters += string.digits
        if use_symbols:
            characters += "!@#$%^&*()_+-=[]{}|;:,.<>?"
        
        if not characters:
            characters = string.ascii_letters + string.digits
        
        password = ''.join(random.choice(characters) for _ in range(length))
        return password