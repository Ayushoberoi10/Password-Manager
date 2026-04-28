import os
from encryption import EncryptionManager

def setup():
    """Initial setup for Password Manager"""
    print("=" * 50)
    print("🔐 PASSWORD MANAGER - INITIAL SETUP")
    print("=" * 50)
    print()
    
    # Create encryption key
    print("📁 Creating encryption key...")
    EncryptionManager()
    print("✅ Encryption key created successfully!")
    
    print()
    print("🎉 Setup complete! You can now run main.py")
    print()

if __name__ == "__main__":
    setup()