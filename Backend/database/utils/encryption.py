"""
Encryption utilities for sensitive data in BroskiesHub V3
Handles mobile number encryption and key management
"""

import os
import logging
from cryptography.fernet import Fernet
from typing import Optional

logger = logging.getLogger(__name__)

class EncryptionManager:
    """Manages encryption and decryption of sensitive data"""
    
    def __init__(self):
        self.key = self._get_or_create_key()
        self.cipher_suite = Fernet(self.key) if self.key else None
    
    def _get_or_create_key(self) -> Optional[bytes]:
        """Get encryption key from environment or create new one"""
        try:
            key_str = os.getenv('ENCRYPTION_KEY')
            if key_str:
                return key_str.encode()
            else:
                logger.warning("ENCRYPTION_KEY not found in environment variables")
                # Generate a new key for development (don't use in production)
                new_key = Fernet.generate_key()
                logger.info("Generated new encryption key. Add to .env file:")
                logger.info(f"ENCRYPTION_KEY={new_key.decode()}")
                return new_key
        except Exception as e:
            logger.error(f"Failed to get encryption key: {str(e)}")
            return None
    
    def encrypt(self, data: str) -> Optional[str]:
        """Encrypt string data"""
        if not self.cipher_suite or not data:
            return None
        
        try:
            encrypted = self.cipher_suite.encrypt(data.encode())
            return encrypted.decode()
        except Exception as e:
            logger.error(f"Encryption failed: {str(e)}")
            return None
    
    def decrypt(self, encrypted_data: str) -> Optional[str]:
        """Decrypt string data"""
        if not self.cipher_suite or not encrypted_data:
            return None
        
        try:
            decrypted = self.cipher_suite.decrypt(encrypted_data.encode())
            return decrypted.decode()
        except Exception as e:
            logger.error(f"Decryption failed: {str(e)}")
            return None
    
    def encrypt_mobile_number(self, mobile_number: str) -> Optional[str]:
        """Encrypt mobile number with validation"""
        if not mobile_number:
            return None
        
        # Basic mobile number validation
        cleaned_number = ''.join(filter(str.isdigit, mobile_number))
        if len(cleaned_number) < 10:
            logger.warning("Invalid mobile number format")
            return None
        
        return self.encrypt(cleaned_number)
    
    def decrypt_mobile_number(self, encrypted_mobile: str) -> Optional[str]:
        """Decrypt mobile number"""
        return self.decrypt(encrypted_mobile)

# Global encryption manager instance
encryption_manager = EncryptionManager()

def encrypt_mobile_number(mobile_number: str) -> Optional[str]:
    """Convenience function to encrypt mobile number"""
    return encryption_manager.encrypt_mobile_number(mobile_number)

def decrypt_mobile_number(encrypted_mobile: str) -> Optional[str]:
    """Convenience function to decrypt mobile number"""
    return encryption_manager.decrypt_mobile_number(encrypted_mobile)

def generate_encryption_key() -> str:
    """Generate a new encryption key"""
    return Fernet.generate_key().decode()

if __name__ == "__main__":
    # Test encryption functionality
    test_mobile = "1234567890"
    
    encrypted = encrypt_mobile_number(test_mobile)
    if encrypted:
        print(f"Encrypted: {encrypted}")
        
        decrypted = decrypt_mobile_number(encrypted)
        if decrypted:
            print(f"Decrypted: {decrypted}")
            print(f"Match: {test_mobile == decrypted}")
        else:
            print("Decryption failed")
    else:
        print("Encryption failed")