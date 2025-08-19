import hashlib
import string
import random

from mysql.connector import Error
from rich import print as printc
from rich.console import Console
from .db_config import db_config
from .env import IS_CONFIG_VALID

try:
  from getpass import getpass
except ImportError:
  #Fallback for getpass possible failure
  getpass = input

console = Console()

def generate_device_secret(length = 10):
  """
  * @description: Generates a random device secret for additional security layer.
  * @args:
  *   length (int): Length of the secret to generate. Defaults to 10.
  * @returns:
  *   str: Random string containing uppercase letters and digits.
  * @example: generate_device_secret(8) -> 'A7B2X9K4'
  """
  # Generating random device secret (uppercase letters + digits)
  characters = string.ascii_uppercase + string.digits
  return ''.join(random.choices(characters, k = length))


# Uses getpass if available - Falls back to input() if if getpass is not supported or fails
def safe_input(prompt: str) -> str:
  """
  * @args:
  *   prompt (str): The prompt message to display to the user.
  * @returns: str: User input string.
  * @note: This function handles KeyboardInterrupt gracefully by
  * falling back to regular input instead of crashing.
  """
  try:
    return getpass(prompt)
  except (Exception, KeyboardInterrupt):
    return input(prompt)


def create_database_and_tables(cursor):
  """
  * @description: Creates the password manager database and required tables.
  * @creates:
  *   - password_manager_db database
  *   - secrets table (masterkey_hash, device_secret)
  *   - entries table (id, sitename, siteurl, email, username, password)
  * @args:
  *   cursor: MySQL database cursor object.
  * @returns: bool: True if successful, False if any error occurred.
  * @note:
  *   Uses IF NOT EXISTS to avoid conflicts with existing databases/tables.
  """
  # Creating database
  try:
    cursor.execute("CREATE DATABASE IF NOT EXISTS password_manager_db")
    printc("[green][+][/green] Database 'password_manager_db' ready")

    # Using the database
    cursor.execute("USE password_manager_db")

    # Creating secrets table
    secrets_query = """CREATE TABLE IF NOT EXISTS password_manager_db.secrets (
        masterkey_hash VARCHAR(255) NOT NULL,
        device_secret VARCHAR(255) NOT NULL
      )
    """
    cursor.execute(secrets_query)
    printc("[green][+][/green] Table 'secrets' ready")

    # Creating entries table
    entries_query = """CREATE TABLE IF NOT EXISTS password_manager_db.entries (
      id INT AUTO_INCREMENT PRIMARY KEY,
        sitename VARCHAR(255) NOT NULL,
        siteurl VARCHAR(255) NOT NULL,
        email VARCHAR(255),
        username VARCHAR(255),
        password TEXT NOT NULL
      )
    """
    cursor.execute(entries_query)
    printc("[green][+][/green] Table 'entries' ready")

    return True

  except Error as e:
    printc(f"[red][!] Database setup error: {e}[/red]")
    return False
## End of create_database_and_tables function


def get_master_password():
  """
  * @description: Prompt user to set up their master password with validation and confirmation.
  * @features:
  *   - Minimum 6 character length requirement
  *   - Password confirmation matching
  *   - 3 attempt limit with graceful failure
  *   - Empty password validation
  * @returns: str or None: The master password if successfully validated,
  * None if validation failed or max attempts exceeded.
  * @note: This function uses safe_input() to hide password input from terminal.
  """
  max_attempts = 3
  attempt = 1

  while attempt <= max_attempts:
    printc(f"[cyan]Enter master password (attempt {attempt}/{max_attempts})[/cyan]")
    master_password = safe_input("Choose a MASTER PASSWORD: \n")

    if not master_password.strip():
      printc("[yellow][!] Password cannot be empty[/yellow]")
      attempt += 1
      continue

    if len(master_password) < 6:
      printc("[yellow][!] Password should be at least 6 characters[/yellow]")
      attempt += 1
      continue

    confirm_password = safe_input("Confirm password: \n")

    if master_password == confirm_password:
      return  master_password
    else:
      printc("[yellow][!]Passwords do NOT match[/yellow]")
      attempt += 1

  printc("[red][!] Too many failed attempts[/red]")
  return None
## End of get_master_password function


def check_existing_config(cursor):
  """
  * @description: Checks if the password manager has already been configured.
  *
  * @args:
  *   cursor: MySQL database cursor object.
  * @returns: bool: True if configuration exists (secrets table has records),
  * False if not configured or on database error.
  * @note: This function is used to prevent accidental reconfiguration
  * and to prompt for data deletion confirmation when needed.
  """
  try:
    cursor.execute("SELECT COUNT(*) FROM password_manager_db.secrets")
    count = cursor.fetchone()[0]
    return count > 0
  except Error:
    return False
## End of check_existing_config function


def config():
  """
  * Main configuration function to set up the password manager.
  * This function orchestrates the complete setup process:
  *   1. Validates environment configuration
  *   2. Establishes database connection
  *   3. Creates database and tables
  *   4. Handles existing configuration (with user confirmation)
  *   5. Prompts for and validates master password
  *   6. Generates device secret
  *   7. Stores encrypted configuration in database
  *
  * @returns: bool: True if setup completed successfully, False on any failure.
  * @features:
  *   - Master password is SHA-256 hashed before storage
  *   - Device secret adds additional security layer
  *   - Existing data deletion requires explicit user confirmation
  *   - All database operations are properly committed or rolled back
  * @errors:
  *   - Database connection failures
  *   - Environment configuration issues
  *   - User cancellation (Ctrl+C)
  *   - Master password validation failures
  """
  printc("[cyan]Starting Password Manager Setup[/cyan]")

  # Checking if environment is properly configured
  if not IS_CONFIG_VALID:
    printc("[red][!] Environment configuration is invalid. Please check your .env file.[/red]")
    return False

  db = db_config()
  if not db:
    printc("[red][!]Failed to connect to database. Setup aborted.[/red]")
    return False

  cursor = db.cursor()

  try:
    # Creating database and tables
    if not create_database_and_tables(cursor):
      return False

    # Check if already configured
    if check_existing_config(cursor):
      printc("[yellow][!] Password manager is already configured![/yellow]")
      response = input("Do you want to reconfigure? This will DELETE all existing data! (yes/no): ")
      if response.lower() not in ['yes', 'y']:
        printc("[cyan]Setup cancelled[/cyan]")
        return True

      # Clearing existing data
      cursor.execute("DELETE FROM password_manager_db.secrets")
      cursor.execute("DELETE FROM password_manager_db.entries")
      printc("[yellow][+] Existing data cleared[/yellow]")

    # Getting master password
    master_password = get_master_password()
    if not master_password:
      printc("[red][!] Setup cancelled[/red]")
      return False

    # Hashing the master password
    hashed_master_password = hashlib.sha256(master_password.encode()).hexdigest()
    printc("[green][+] Master password hashed[/green]")

    # Generating device secret
    device_secret = generate_device_secret()
    printc("[green][+] Device secret generated[/green]")

    # Storing in database
    query = "INSERT INTO password_manager_db.secrets (masterkey_hash, device_secret) VALUES (%s, %s)"
    values = (hashed_master_password, device_secret)
    cursor.execute(query, values)
    db.commit()

    printc("[green][+] Configuration saved to database[/green]")
    printc("[green][+] Password Manager setup completed successfully![/green]")
    printc("[cyan]You can now use the password manager with your master password.[/cyan]")

    return True

  except Error as e:
    printc(f"[red][!] Setup failed: {e}[/red]")
    return False
  except KeyboardInterrupt:
    printc("\n[yellow][!] Setup cancelled by user[/yellow]")
    return False
  finally:
    if db.is_connected():
      cursor.close()
      db.close()
## End of config function

if __name__ == "__main__":
    config()