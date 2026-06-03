import os
import json
import base64
from pathlib import Path
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC


class CredentialVault:
    """Encrypted credential storage for job portal logins."""
    
    def __init__(self, vault_path: str = None, master_password: str = None):
        self.vault_path = Path(vault_path or os.path.expanduser("~/.job_recommender/credentials.enc"))
        self.vault_path.parent.mkdir(parents=True, exist_ok=True)
        
        self._master_password = master_password or os.getenv("VAULT_MASTER_PASSWORD", "default_change_me")
        self._fernet = self._create_fernet()
        self._credentials = self._load_vault()
    
    def _create_fernet(self) -> Fernet:
        """Create Fernet cipher from master password using PBKDF2."""
        salt = b"job_recommender_salt_v1"  # In production, use unique salt per user
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=480000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(self._master_password.encode()))
        return Fernet(key)
    
    def _load_vault(self) -> dict:
        """Load and decrypt credentials from vault file."""
        if not self.vault_path.exists():
            return {}
        
        try:
            encrypted_data = self.vault_path.read_bytes()
            decrypted_data = self._fernet.decrypt(encrypted_data)
            return json.loads(decrypted_data.decode())
        except Exception:
            return {}
    
    def _save_vault(self):
        """Encrypt and save credentials to vault file."""
        data = json.dumps(self._credentials).encode()
        encrypted_data = self._fernet.encrypt(data)
        self.vault_path.write_bytes(encrypted_data)
    
    def store_credential(self, platform: str, email: str, password: str, extra: dict = None):
        """Store credentials for a platform."""
        self._credentials[platform.lower()] = {
            "email": email,
            "password": password,
            "extra": extra or {}
        }
        self._save_vault()
    
    def get_credential(self, platform: str) -> dict | None:
        """Retrieve credentials for a platform."""
        return self._credentials.get(platform.lower())
    
    def delete_credential(self, platform: str) -> bool:
        """Delete credentials for a platform."""
        platform = platform.lower()
        if platform in self._credentials:
            del self._credentials[platform]
            self._save_vault()
            return True
        return False
    
    def list_platforms(self) -> list[str]:
        """List all platforms with stored credentials."""
        return list(self._credentials.keys())
    
    def has_credential(self, platform: str) -> bool:
        """Check if credentials exist for a platform."""
        return platform.lower() in self._credentials
