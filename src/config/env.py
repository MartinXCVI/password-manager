import os
from pathlib import Path
from rich.console import Console
from dotenv import load_dotenv

console = Console()

# Finding .env file (in project root)
BASE_DIR = Path(__file__).resolve().parent.parent.parent
ENV_FILE = BASE_DIR / '.env'

# Loading environment variables
load_dotenv(ENV_FILE)

# Database configuration class that loads settings from environment variables.
class DatabaseConfig:
  HOST = os.getenv('DB_HOST', 'localhost')
  USER = os.getenv('DB_USER')
  PASSWORD = os.getenv('DB_PASSWORD')
  PORT = int(os.getenv('DB_PORT', 3306))
  DATABASE = os.getenv('DB_NAME', 'password_manager_db')

# Application configuration class for general application settings.
class AppConfig:
  # Environment (development, production, etc.)
  ENVIRONMENT = os.getenv('APP_ENV', 'development')

  # Debug mode
  DEBUG = os.getenv('DEBUG', 'False').lower() in ('true', '1', 'yes', 'on')


def validate_config():
  """
  * @description: Validate that all required environment variables are present.
  * @returns:
  *   tuple: (is_valid, missing_vars)
  *     - is_valid (bool): True if all required variables are present
  *     - missing_vars (list): List of missing required variable names
  * @required:
  *   - DB_USER: Database username
  *   - DB_PASSWORD: Database password
  """
  required_vars = ['DB_USER', 'DB_PASSWORD']
  missing_vars = []

  for var in required_vars:
    if not os.getenv(var):
      missing_vars.append(var)

  return len(missing_vars) == 0, missing_vars
## End of validate_config function


# Export of configs
DB_CONFIG = DatabaseConfig()
APP_CONFIG = AppConfig()

# Validating configuration on import
IS_CONFIG_VALID, MISSING_VARS = validate_config()

if not IS_CONFIG_VALID:
  console.print(f"[red][!] Missing required environment variables: {', '.join(MISSING_VARS)}[/red]")
  console.print("[yellow]Please check your .env file or environment variables[/yellow]")

  if APP_CONFIG.DEBUG:
    console.print(f"[cyan]Looking for .env file at: {ENV_FILE}[/cyan]")
    console.print(f"[cyan].env file exists: {ENV_FILE.exists()}[/cyan]")
