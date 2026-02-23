"""
DenetmenBot - Minimal Discord Bot Implementation
"""
import discord
from discord.ext import commands
from database import Database
from tools.logger import DiscordLogger


class DenetmenBot(commands.Bot):
    """Minimal Discord Bot class"""
    
    def __init__(self, token: str):
        # Basic intents (members required for character register: find user by name)
        intents = discord.Intents.default()
        intents.message_content = True
        intents.members = True
        
        super().__init__(
            command_prefix="!",
            intents=intents,
            help_command=None
        )
        
        self.token = token
        # Initialize database (tables will be created via admin command)
        self.db = Database()
        self.logger = DiscordLogger(self)
        print("📊 Veritabanı bağlantısı hazırlandı...")
    
    async def setup_hook(self):
        """Called when bot is starting up"""
        print("🔧 Bot başlatılıyor...")
        
        # Load PlayerCog
        try:
            from cogs.playerCog import setup as setup_player
            await setup_player(self, self.db)
            print("✅ PlayerCog yüklendi...")
        except Exception as e:
            print(f"❌ PlayerCog yükleme hatası: {e}")
        
        # Load AdminCog
        try:
            from cogs.adminCog import setup as setup_admin
            await setup_admin(self, self.db)
            print("✅ AdminCog yüklendi...")
        except Exception as e:
            print(f"❌ AdminCog yükleme hatası: {e}")
        
        # Load HelpCog
        try:
            from cogs.helpCog import setup as setup_help
            await setup_help(self, self.db)
            print("✅ HelpCog yüklendi...")
        except Exception as e:
            print(f"❌ HelpCog yükleme hatası: {e}")
        
        # Load MessageCog (naber vb. metin mesajları)
        try:
            from cogs.messageCog import setup as setup_message
            await setup_message(self, self.db)
            print("✅ MessageCog yüklendi...")
        except Exception as e:
            print(f"❌ MessageCog yükleme hatası: {e}")
        
        # Sync slash commands
        try:
            synced = await self.tree.sync()
            print(f"✅ {len(synced)} slash command senkronize edildi...")
        except Exception as e:
            print(f"⚠️ Slash command senkronizasyon hatası: {e}")
    
    async def on_ready(self):
        """Called when bot is ready"""
        print(f"✅ Bot giriş yaptı: {self.user}")
        print(f"📊 {len(self.guilds)} sunucuda aktif")

    async def on_interaction(self, interaction: discord.Interaction):
        """Her slash komut kullanımını 'bot komut' kanalına loglar (initdb sonrası kanal varsa)."""
        if interaction.type != discord.InteractionType.application_command:
            return
        if not interaction.guild or not interaction.user:
            return
        command_name = getattr(interaction.command, "name", None) if interaction.command else None
        if not command_name:
            return
        detail_parts = []
        if interaction.data and isinstance(interaction.data.get("options"), list):
            for o in interaction.data["options"][:8]:
                if isinstance(o, dict) and o.get("name"):
                    val = o.get("value")
                    detail_parts.append(f"{o['name']}={val}" if val is not None else o["name"])
        detail = " | ".join(detail_parts) if detail_parts else ""
        try:
            await self.logger.log_command(interaction.guild, command_name, interaction.user, detail)
        except Exception:
            pass

    async def on_command_error(self, ctx: commands.Context, error: commands.CommandError):
        """Global error handler"""
        if isinstance(error, commands.CommandNotFound):
            return
        
        print(f"❌ Komut hatası: {error}")
    
    def run(self):
        """Start the bot"""
        super().run(self.token)
