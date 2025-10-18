from cryptography.fernet import Fernet
from app.core.config import settings
import base64

class TokenEncryption:
    def __init__(self):
        # Use SECRET_KEY to derive a Fernet key
        key = base64.urlsafe_b64encode(settings.SECRET_KEY.encode()[:32].ljust(32, b'0'))
        self.fernet = Fernet(key)

    def encrypt_token(self, token: str) -> str:
        """Encrypt an access token before storing in database"""
        return self.fernet.encrypt(token.encode()).decode()

    def decrypt_token(self, encrypted_token: str) -> str:
        """Decrypt an access token retrieved from database"""
        return self.fernet.decrypt(encrypted_token.encode()).decode()

token_encryption = TokenEncryption()