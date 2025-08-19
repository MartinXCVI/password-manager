import mysql.connector

from mysql.connector import Error
from rich.console import Console
from src.config.env import DB_CONFIG, IS_CONFIG_VALID, MISSING_VARS


console = Console()

def db_config():
  """
  * @description: Establishes and returns a MySQL database connection.
  *   - Environment configuration validation
  *   - Connection establishment with error handling
  *   - Helpful error messages for common connection issues
  *   - Server information display on successful connection
  * @returns:
  *   mysql.connector.connection.MySQLConnection or None:
  *   Database connection object if successful, None if failed.
  * @errors:
  *   - 1045: Access denied - credential issues
  *   - 2003: Can't connect - server not running/network issues
  *   - 1049: Unknown database - database doesn't exist (normal for first setup)
  *   - Generic MySQL and unexpected errors
  * @dependencies: Requires valid DB_CONFIG with HOST, USER, PASSWORD,
  * PORT values from environment variables or .env file.
  """
  # Checking if configuration is valid
  if not IS_CONFIG_VALID:
    console.print(f"[red][!] Missing required environment variables: {', '.join(MISSING_VARS)}[/red]")
    console.print("[yellow]Tip: Check your .env file[/yellow]")
    return None

  db_connection = None

  try:
    db_connection = mysql.connector.connect(
      host = DB_CONFIG.HOST,
      user = DB_CONFIG.USER,
      password = DB_CONFIG.PASSWORD,
      port = DB_CONFIG.PORT,
    )

    if db_connection.is_connected():
      server_info = db_connection.get_server_info()
      console.print(f"[green][+] Connected to MySQL Server {server_info} at {DB_CONFIG.HOST}:{DB_CONFIG.PORT}[/green]")

  except Error as e:
    console.print(f"[red][!] MySQL Error: {e.errno}: {e.msg}[/red]")

    # Helpful error messages
    if e.errno == 1045:  # Access denied
      console.print("[yellow]Check your database credentials in .env file[/yellow]")
    elif e.errno == 2003:  # Can't connect
      console.print(f"[yellow]Cannot connect to MySQL server. Is it running on {DB_CONFIG.HOST}:{DB_CONFIG.PORT}?[/yellow]")
    elif e.errno == 1049:  # Unknown database
      console.print(
        f"[yellow]Database '{DB_CONFIG.DATABASE}' doesn't exist yet (this is normal for first setup)[/yellow]")

  except Exception as e:
    console.print(f"[red][!] Unexpected error: {e}[/red]")

  return db_connection
## End of db_config function


def test_connection():
  """
  * @description: Tests the database connection and return success status.
  * This function attempts to establish a database connection and immediately
  * closes it, providing a quick way to validate database connectivity without
  * maintaining an open connection.
  * @returns: bool: True if connection successful, False if failed.
  * @effects:
  *   - Prints colored status messages to console
  *   - Automatically closes the test connection
  *   - Does not raise exceptions (returns False instead)
  """
  conn = db_config()
  if conn and conn.is_connected():
    console.print("[green][+] Database connection test successful[/green]")
    conn.close()
    return True
  else:
    console.print("[red][!] Database connection test failed[/red]")
    return False
## End of test_connection function


if __name__ == "__main__":
  # Test connection when run directly
  console.print("[cyan]Testing database connection...[/cyan]")
  test_connection()