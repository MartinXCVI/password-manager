import pyperclip
from rich import print as printc
from rich.console import Console
from rich.table import Table
from ..config.db_config import db_config
from ..utils.crypto_utils import password_crypto

console = Console()

def retrieve_entries(master_password, device_secret, search, decrypt_password = False):
  """
  * @description: Retrieves password entries from the database.
  * @args:
  *   master_password: User's master password
  *   device_secret: Device-specific secret from database
  *   search: Dictionary containing search criteria
  *   decrypt_password: Whether to decrypt and copy password to clipboard
  """
  try:
    db = db_config()
    cursor = db.cursor()

    if len(search) == 0:
      query = "SELECT * FROM password_manager_db.entries"
      cursor.execute(query)
    else:
      query = "SELECT * FROM password_manager_db.entries WHERE "
      conditions = []
      values = []

      for key, value in search.items():
        conditions.append(f"{key} = %s")
        values.append(value)

      query += " AND ".join(conditions)
      cursor.execute(query, tuple(values))

    results = cursor.fetchall()

    if len(results) == 0:
      printc("[yellow][-][/yellow] No results for the search")
      return

    # Displaying results in table format
    if (decrypt_password and len(results) > 1) or (not decrypt_password):
      table = Table(title = "Results")
      table.add_column("ID")
      table.add_column("Site Name")
      table.add_column("URL")
      table.add_column("Email")
      table.add_column("Username")
      table.add_column("Password")

      for result in results:
        table.add_row(
          str(result[0]),
          str(result[1]),
          str(result[2]),
          str(result[3]),
          str(result[4]),
          "{hidden}"
        )
      console.print(table)
      return

    if len(results) == 1 and decrypt_password:
      try:
        encrypted_password = results[0][5]  # password field
        decrypted_password = password_crypto.decrypt(master_password, device_secret, encrypted_password)
        pyperclip.copy(decrypted_password)
        printc("[green][+][/green] Password copied to clipboard")
      except Exception as e:
        printc(f"[red][-][/red] Decryption failed: {e}")

  except Exception as e:
    printc(f"[red][-][/red] Database error: {e}")
  finally:
    if 'db' in locals():
      db.close()

## End of retrieve_entries function