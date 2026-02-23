"""
Bot configuration settings
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Proje kök dizini: config.py bu dizinde olduğu için tek dirname yeterli.
# __file__ ile çalıştığı bilgisayardan bağımsız olur; sunucuya taşındığında da
# doğru db/, .cursor/ vb. yolları üretir.
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = Path(PROJECT_ROOT)

# Database
DATABASE_PATH = os.getenv("DATABASE_PATH", str(ROOT_DIR / "db" / "dnd.db"))

# Discord Bot
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
COMMAND_PREFIX = os.getenv("COMMAND_PREFIX", "!")

# Bot Settings
BOT_NAME = "Denetmen"
BOT_DESCRIPTION = "mei Karakter Yönetim Botu"

# Logging
LOG_CATEGORY_NAME = "Denetmen"
LOG_CHANNEL_NAME = "log"
BOT_KOMUT_CHANNEL_NAME = "bot komut"

# Permissions. 0 = tanımsız; .env'de gerçek Discord admin rol ID'si verilmeli.
ADMIN_ROLE_ID = int(os.getenv("ADMIN_ROLE_ID", "0"))

# Naber: Bu Discord kullanıcı ID'si "naber" yazdığında özel mesaj kullanılır. 0 = kapalı.
NABER_VIP_USER_ID = int(os.getenv("NABER_VIP_USER_ID", "0"))

# Cooldowns (seconds)
COMMAND_COOLDOWN = 3.0
ADMIN_COMMAND_COOLDOWN = 1.0

# Validation
MAX_MESSAGE_LENGTH = 2000
MAX_NAME_LENGTH = 100
MAX_DESCRIPTION_LENGTH = 1000
