from rich import print as printc
from ..config.db_config import db_config
from ..utils.crypto_utils import password_crypto


try:
  from getpass import getpass
except ImportError:
  #Fallback for getpass possible failure
  getpass = input

# Uses getpass if available - Falls back to input() if the terminal has no support for getpass
def safe_input(prompt: str) -> str:
  try:
    return getpass(prompt)
  except (Exception, KeyboardInterrupt):
    return input(prompt)

def add_entry(master_password: str, device_secret: str, sitename: str, siteurl: str, email: str, username: str):
  """
  * @description: Adds a new password entry to the database.
  * @args:
  *   master_password: User's master password
  *   device_secret: Device-specific secret from database
  *   sitename: Name of the site/service
  *   siteurl: URL of the site
  *   email: Email associated with the account
  *   username: Username for the account
  """
  # Getting the password
  password = safe_input("Password: ")
  ### master_key = compute_master_key(master_password, device_secret)
  try:
    encrypted_password = password_crypto.encrypt(master_password, device_secret, password)
  except Exception as e:
    printc(f"[red][-][/red] Encryption failed: {e}")
    return

  # Adding to database
  try:
    db = db_config()
    cursor = db.cursor()
    query = """INSERT INTO password_manager_db.entries (
        sitename, siteurl, email, username, password
      ) VALUES (
        %s, %s, %s, %s, %s
      )
    """
    value = (sitename, siteurl, email, username, encrypted_password)
    cursor.execute(query, value)
    db.commit()
    db.close()

    printc("[green][+][/green] Added entry successfully")
  except Exception as e:
    printc(f"[red][-][/red] Database error: {e}")
    if 'db' in locals():
      db.close()

## End of add_entry function