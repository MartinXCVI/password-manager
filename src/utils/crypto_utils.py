import base64
import hashlib
import hmac
import os
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding, hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend


class CryptographyError(Exception):
  """
  * @description: Custom exception for cryptography operations.
  * This exception is raised when any cryptographic operation fails,
  * @attributes:
  *   message (str): Human-readable error description
  """
  pass


class PasswordCrypto:
  """
  * Password encryption/decryption utility with encrypt-then-authenticate pattern using:
  *   - AES-256-CBC for encryption (with random IV per operation)
  *   - PBKDF2-HMAC-SHA256 for key derivation (configurable iterations)
  *   - HMAC-SHA256 for authentication and integrity verification
  *   - Base64 encoding for safe text storage/transmission
  *
  * @format: base64(salt + iv + hmac + encrypted_data)
  * @attributes:
  *   iterations (int): PBKDF2 iteration count (higher = more secure but slower)
  *   key_length (int): AES key length in bytes (32 for AES-256)
  *   iv_length (int): Initialization vector length in bytes (16 for AES)
  *   salt_length (int): Salt length in bytes (16 recommended minimum)
  """

  def __init__(self, iterations=100000):
    """
    * @description: Initializes the crypto utility.
    * @args:
    *   iterations: Number of PBKDF2 iterations (higher = more secure but slower)
    *   Defaults to 100,000
    """
    self.iterations = iterations
    self.key_length = 32  # 256 bits for AES-256
    self.iv_length = 16  # 128 bits for AES block size
    self.salt_length = 16  # 128 bits for salt

  def _derive_key(self, password: str, salt: bytes) -> bytes:
    """
    * @description: Derives a cryptographic key from a password using PBKDF2.
    * @args:
    *   password: Master password string
    *   salt: Random salt bytes
    * @returns: Derived key bytes
    """
    kdf = PBKDF2HMAC(
      algorithm=hashes.SHA256(),
      length=self.key_length,
      salt=salt,
      iterations=self.iterations,
      backend=default_backend()
    )

    return kdf.derive(password.encode('utf-8'))
  ## End of _derive_key

  def _add_padding(self, data: bytes) -> bytes:
    """
    * @description: Adds PKCS7 padding to data for block cipher compatibility
    * @args: data (bytes): Raw data to be padded
    * @returns: bytes: Padded data ready for block cipher encryption
    """
    padder = padding.PKCS7(128).padder()  # 128 bits = 16 bytes
    padded_data = padder.update(data)
    padded_data += padder.finalize()
    return padded_data
  ## End of _add_padding

  def _remove_padding(self, data: bytes) -> bytes:
    """
    * @description: Removes PKCS7 padding from data
    * @args: data (bytes): Padded data from block cipher decryption
    * @returns: bytes: Original unpadded data
    """
    try:
      unpadder = padding.PKCS7(128).unpadder()
      unpadded_data = unpadder.update(data)
      unpadded_data += unpadder.finalize()
      return unpadded_data

    except ValueError as e:
      raise CryptographyError(f"Invalid padding: {e}")
  ## End of _remove_padding

  def _generate_hmac(self, key: bytes, data: bytes) -> bytes:
    """
    * @description: Generates HMAC for data integrity verification.
    * @args:
    *   key (bytes): Secret key for HMAC generation
    *   data (bytes): Data to be authenticated
    * @returns: bytes: 32-byte HMAC digest
    """
    return hmac.new(key, data, hashlib.sha256).digest()
  ## End of _generate_hmac

  def _verify_hmac(self, key: bytes, data: bytes, expected_hmac: bytes) -> bool:
    """
    * @description: Verifies HMAC to ensure data integrity.
    * @args:
    *   key (bytes): Secret key used for HMAC generation
    *   data (bytes): Data to verify
    *   expected_hmac (bytes): The HMAC to verify against
    * @returns: bool: True if HMAC is valid, False if invalid or tampered
    """
    computed_hmac = self._generate_hmac(key, data)
    return hmac.compare_digest(computed_hmac, expected_hmac)
  ## End of _verify_hmac

  def encrypt(self, master_password: str, device_secret: str, plaintext: str) -> str:
    """
    * @description: Encrypts plaintext using master password and device secret.
    * @format: base64(salt + iv + hmac + encrypted_data)
    * @args:
    *   master_password: User's master password
    *   device_secret: Device-specific secret (from database)
    *   plaintext: Text to encrypt
    * @returns: Base64 encoded encrypted data
    * @Error: CryptographyError if encryption fails
    """
    try:
      # Combining master password and device secret for enhanced security
      combined_key = f"{master_password}:{device_secret}"

      # Generating random salt and IV (Initialization vector)
      salt = os.urandom(self.salt_length)
      iv = os.urandom(self.iv_length)

      # Deriving encryption key from password
      key = self._derive_key(combined_key, salt)

      # Preparing data for encryption
      data = plaintext.encode('utf-8')
      padded_data = self._add_padding(data)

      # Creating cipher and encrypt
      cipher = Cipher(
        algorithms.AES(key),
        modes.CBC(iv),
        backend=default_backend()
      )
      encryptor = cipher.encryptor()
      encrypted_data = encryptor.update(padded_data) + encryptor.finalize()

      # Generating HMAC for integrity
      hmac_data = salt + iv + encrypted_data
      hmac_digest = self._generate_hmac(key, hmac_data)

      # Combining all components: salt + iv + hmac + encrypted_data
      final_data = salt + iv + hmac_digest + encrypted_data

      # Returning base64 encoded result
      return base64.b64encode(final_data).decode('utf-8')

    except Exception as e:
      raise CryptographyError(f"Encryption failed: {e}")
  ## End of encrypt function

  def decrypt(self, master_password: str, device_secret: str, encrypted_data: str) -> str:
    """
    * @description: Decrypts encrypted data using master password and device secret.
    * @args:
    *   master_password: User's master password
    *   device_secret: Device-specific secret (from database)
    *   encrypted_data: Base64 encoded encrypted data
    * @returns: Decrypted plaintext
    * @error: CryptographyError if decryption fails or data is tampered
    """
    try:
      # Decoding base64 data
      data = base64.b64decode(encrypted_data.encode('utf-8'))

      # Extracting components
      salt = data[:self.salt_length]
      iv = data[self.salt_length:self.salt_length + self.iv_length]
      hmac_digest = data[self.salt_length + self.iv_length:self.salt_length + self.iv_length + 32]
      ciphertext = data[self.salt_length + self.iv_length + 32:]

      # Validating data length
      if len(data) < self.salt_length + self.iv_length + 32:
        raise CryptographyError("Invalid encrypted data format")

      # Deriving key using same process as encryption
      combined_key = f"{master_password}:{device_secret}"
      key = self._derive_key(combined_key, salt)

      # Verifying HMAC to ensure data integrity
      hmac_data = salt + iv + ciphertext
      if not self._verify_hmac(key, hmac_data, hmac_digest):
        raise CryptographyError("Data integrity check failed - possible tampering")

      # Decrypting data
      cipher = Cipher(
        algorithms.AES(key),
        modes.CBC(iv),
        backend=default_backend()
      )
      decryptor = cipher.decryptor()
      padded_plaintext = decryptor.update(ciphertext) + decryptor.finalize()

      # Remove padding and return
      plaintext = self._remove_padding(padded_plaintext)
      return plaintext.decode('utf-8')

    except Exception as e:
      raise CryptographyError(f"Decryption failed: {e}")
  ## End of decrypt function

## End of PasswordCrypto class

# Creating a global instance for easy use
password_crypto = PasswordCrypto()