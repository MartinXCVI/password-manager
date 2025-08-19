import argparse
import hashlib
import pyperclip

from .config.db_config import db_config
from rich import print as printc
from .helpers.add_entry import add_entry
from .helpers.retrieve_entry import retrieve_entries
from .utils.generate_password import generate_password

try:
  from getpass import getpass
except ImportError:
  #Fallback for getpass possible failure
  getpass = input

# Uses getpass if available - Falls back to input() if the terminal has no support for getpass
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

parser = argparse.ArgumentParser(
  description = "Secure command-line password manager with encryption support",
  epilog="Example: python -m password_manager.py add -s 'GitHub' -u 'github.com' -l 'myusername'"
)
parser.add_argument(
    "option",
    help="Operation to perform: (a)dd new entry / (e)xtract existing entries / (g)enerate password"
)
parser.add_argument("-s", "--name", help = "Site or service name")
parser.add_argument("-u", "--url", help = "Site URL")
parser.add_argument("-e", "--email", help = "Email address")
parser.add_argument("-l", "--login", help = "Username or login identifier")
parser.add_argument("--length", help = "Length of the password to generate (6-128 characters)", type = int)
parser.add_argument("-c", "--copy", action = "store_true", help = "Copy retrieved password to clipboard automatically")

args = parser.parse_args()

def input_and_validate_master_password():
  """
  * @description: Validates master password against stored hash and return master password + device secret.
  * @returns: list: [master_password, device_secret] if valid, None if invalid
  """
  db = None
  cursor = None

  try:
    master_password = safe_input("MASTER PASSWORD: ")
    if not master_password:
      printc("[red][!] Master password cannot be empty[/red]")
      return None

    hashed_master_password = hashlib.sha256(master_password.encode()).hexdigest()

    db = db_config()
    if not db:
      printc("[red][!] Failed to connect to database[/red]")
      return None

    cursor = db.cursor()

    query = "SELECT masterkey_hash, device_secret FROM password_manager_db.secrets"
    cursor.execute(query)
    result = cursor.fetchall()

    if not result:
      printc("[red][!] No master password found in database[/red]")
      printc("[yellow]Tip: Run the configuration setup first[/yellow]")
      return None

    stored_hash = result[0][0]
    device_secret = result[0][1]

    if hashed_master_password != stored_hash:
      printc("[red][!] WRONG MASTER PASSWORD! [/red]")
      return None

    return [master_password, device_secret]

  except Exception as e:
    printc(f"[red][!] Database error: {str(e)}[/red]")
    return None
  finally:
    if cursor:
      cursor.close()
    if db and db.is_connected():
      db.close()

## End of input_and_validate_master_password function

def main():
  """
  * @description: Main application entry point that
  * handles command-line arguments and operations.
  * @features: Processes command-line arguments to determine which operation to perform:
  *   - add/a: Add a new password entry to the database
  *   - extract/e: Retrieve and display existing password entries
  *   - generate/g: Generate a secure password and copy to clipboard
  *
  * @note: Each operation includes proper validation, error handling, and user feedback.
  * Master password authentication is required for add and extract operations.
  """
  if args.option in ["add", "a"]:
    # Validating required arguments for adding entries
    missing_args = []
    if args.name is None:
      missing_args.append("Site Name (-s)")
    if args.url is None:
      missing_args.append("Site URL (-u)")
    if args.login is None:
      missing_args.append("Site Login (-l)")

    # Displays missing arguments errors
    if missing_args:
      for arg in missing_args:
        printc(f"[red][!][/red] {arg} required")
      return

    if args.email is None:
      args.email = "" #Empty string if no email provided

    # Validating master password and getting credentials
    credentials = input_and_validate_master_password()
    if credentials is None:
      return

    master_password, device_secret = credentials

    # Attempting to add entries
    try:
      add_entry(master_password, device_secret, args.name, args.url, args.email, args.login)
    except Exception as e:
      printc(f"[red][!] Failed to add entry: {str(e)}[/red]")

  elif args.option in ["extract","e"]:
    # Validating master password and getting credentials
    credentials = input_and_validate_master_password()
    if credentials is None:
      return

    master_password, device_secret = credentials

    # Building search criteria from provided arguments
    search = {}
    if args.name is not None:
      search["sitename"] = args.name
    if args.url is not None:
      search["siteurl"] = args.url
    if args.email is not None:
      search["email"] = args.email
    if args.login is not None:
      search["username"] = args.login

    # Attempting to retrieve entries
    try:
      retrieve_entries(master_password, device_secret, search, decrypt_password = args.copy)
    except Exception as e:
      printc(f"[red][!] Failed to retrieve entries: {str(e)}[/red]")

  elif args.option in ["generate", "g"]:
    """Secure password generation handling"""
    # Validate password length argument
    if args.length is None:
      printc("[red][+][/red] Specify length of the password to generate (--length)")
      return

    if args.length < 1 or args.length > 128:
      printc("[red][!] Password length must be between 1 and 128[/red]")
      return
    # Attempt to generate password and copy to clipboard
    try:
      password = generate_password(args.length)
      pyperclip.copy(password)
      printc(f"[green][+] {args.length}-character password generated and copied to clipboard[/green]")
    except Exception as e:
      printc(f"[red][!] Failed to generate password: {str(e)}[/red]")
### End of main function

if __name__ == "__main__":
    main()