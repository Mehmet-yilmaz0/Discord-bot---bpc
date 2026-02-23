"""
Discord Logger tool for logging messages to Discord channels
"""
import discord
from discord.ext import commands
from typing import Optional
from datetime import datetime
from config import (
    LOG_CATEGORY_NAME,
    LOG_CHANNEL_NAME,
    BOT_KOMUT_CHANNEL_NAME,
    ADMIN_ROLE_ID,
)


class DiscordLogger:
    """Discord logger for sending log messages to Discord channels"""

    def __init__(self, bot: commands.Bot):
        """
        Initialize DiscordLogger instance
        """
        self.bot = bot
        self.category_name = LOG_CATEGORY_NAME
        self.log_channel_name = LOG_CHANNEL_NAME
        self.bot_komut_channel_name = BOT_KOMUT_CHANNEL_NAME
        self.log_channel: Optional[discord.TextChannel] = None
        self.bot_komut_channel: Optional[discord.TextChannel] = None
        self.category: Optional[discord.CategoryChannel] = None

    def _admin_overwrites(self, guild: discord.Guild) -> dict:
        """Category/channel overwrites: sadece ADMIN_ROLE_ID okuyabilsin, bot yazabilsin."""
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(read_messages=False),
            guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True),
        }
        if ADMIN_ROLE_ID and ADMIN_ROLE_ID > 0:
            admin_role = guild.get_role(ADMIN_ROLE_ID)
            if admin_role:
                overwrites[admin_role] = discord.PermissionOverwrite(read_messages=True, send_messages=False)
        return overwrites

    async def start(self, guild: discord.Guild):
        """
        Initialize logger: initdb çalıştırıldığında Denetmen kategorisi,
        log ve bot komut kanalları oluşturulur. Sadece ADMIN_ROLE_ID rolü okuyabilir.
        Returns: None
        """
        try:
            overwrites = self._admin_overwrites(guild)

            # Find or create category
            category = discord.utils.get(guild.categories, name=self.category_name)

            if not category:
                category = await guild.create_category(
                    name=self.category_name,
                    overwrites=overwrites,
                )

            self.category = category

            # Find or create "log" channel
            log_channel = discord.utils.get(category.text_channels, name=self.log_channel_name)
            if not log_channel:
                log_channel = await category.create_text_channel(
                    name=self.log_channel_name,
                    overwrites=overwrites,
                )
            self.log_channel = log_channel

            # Find or create "bot komut" channel
            bot_komut = discord.utils.get(category.text_channels, name=self.bot_komut_channel_name)
            if not bot_komut:
                bot_komut = await category.create_text_channel(
                    name=self.bot_komut_channel_name,
                    overwrites=overwrites,
                )
            self.bot_komut_channel = bot_komut

        except discord.Forbidden:
            print(f"[LOGGER ERROR] Permission denied: Cannot create category/channel in {guild.name}")
        except Exception as e:
            print(f"[LOGGER ERROR] Failed to initialize logger in {guild.name}: {e}")

    async def _get_log_channel(self, guild: discord.Guild) -> Optional[discord.TextChannel]:
        """
        Get or find the log channel in the guild
        Returns: discord.TextChannel or None if not found
        """
        if self.log_channel and self.log_channel.guild == guild:
            return self.log_channel

        category = discord.utils.get(guild.categories, name=self.category_name)
        if category:
            channel = discord.utils.get(category.text_channels, name=self.log_channel_name)
        else:
            channel = discord.utils.get(guild.text_channels, name=self.log_channel_name)

        if channel:
            self.log_channel = channel
        return channel

    async def _get_bot_komut_channel(self, guild: discord.Guild) -> Optional[discord.TextChannel]:
        """
        Get or find the "bot komut" channel in the guild
        Returns: discord.TextChannel or None if not found
        """
        if self.bot_komut_channel and self.bot_komut_channel.guild == guild:
            return self.bot_komut_channel

        category = discord.utils.get(guild.categories, name=self.category_name)
        if category:
            channel = discord.utils.get(category.text_channels, name=self.bot_komut_channel_name)
        else:
            channel = discord.utils.get(guild.text_channels, name=self.bot_komut_channel_name)

        if channel:
            self.bot_komut_channel = channel
        return channel

    def _get_color(self, level: str) -> int:
        """
        Get color code for log level
        Returns: int - Discord color code
        """
        colors = {
            "info": 0x3498db,
            "warning": 0xf39c12,
            "error": 0xe74c3c,
            "debug": 0x95a5a6,
            "success": 0x2ecc71,
        }
        return colors.get(level.lower(), 0x3498db)

    def _get_emoji(self, level: str) -> str:
        """
        Get emoji for log level
        Returns: str - Emoji string
        """
        emojis = {
            "info": "ℹ️",
            "warning": "⚠️",
            "error": "❌",
            "debug": "🔍",
            "success": "✅",
        }
        return emojis.get(level.lower(), "ℹ️")

    async def log(
        self,
        guild: discord.Guild,
        message: str,
        level: str = "info",
    ):
        """
        Send log message to "log" channel
        Returns: None
        """
        channel = (
            self.log_channel
            if (self.log_channel and self.log_channel.guild == guild)
            else await self._get_log_channel(guild)
        )

        if not channel:
            print(f"[{level.upper()}] {message}")
            return

        try:
            embed = discord.Embed(
                title=f"{self._get_emoji(level)} {level.upper()}",
                description=message,
                color=self._get_color(level),
                timestamp=datetime.utcnow(),
            )
            await channel.send(embed=embed)
        except discord.Forbidden:
            print(f"[{level.upper()}] Permission denied: Cannot send log to {channel.name}")
        except Exception as e:
            print(f"[{level.upper()}] Logger error: {e}")

    async def log_command(
        self,
        guild: discord.Guild,
        command_name: str,
        user: discord.User,
        detail: str = "",
    ):
        """
        Log slash command usage to "log" channel (LOG_CHANNEL_NAME)
        Returns: None
        """
        channel = (
            self.log_channel
            if (self.log_channel and self.log_channel.guild == guild)
            else await self._get_log_channel(guild)
        )

        if not channel:
            print(f"[KOMUT] /{command_name} — {user} ({user.id}) — {detail}")
            return

        try:
            desc = f"**Komut:** `/{command_name}`\n**Kullanıcı:** {user.mention} (`{user.display_name}`)"
            if detail:
                desc += f"\n**Detay:** {detail}"
            embed = discord.Embed(
                title="📌 Slash komut kullanıldı",
                description=desc,
                color=0x9B59B6,
                timestamp=datetime.utcnow(),
            )
            embed.set_footer(text=f"User ID: {user.id}")
            await channel.send(embed=embed)
        except discord.Forbidden:
            print(f"[KOMUT] Permission denied: Cannot send to {channel.name}")
        except Exception as e:
            print(f"[KOMUT] Logger error: {e}")

    async def info(self, guild: discord.Guild, message: str):
        """Send info level log message to log channel."""
        await self.log(guild, message, "info")

    async def warning(self, guild: discord.Guild, message: str):
        """Send warning level log message to log channel."""
        await self.log(guild, message, "warning")

    async def error(self, guild: discord.Guild, message: str):
        """Send error level log message to log channel."""
        await self.log(guild, message, "error")

    async def debug(self, guild: discord.Guild, message: str):
        """Send debug level log message to log channel."""
        await self.log(guild, message, "debug")

    async def success(self, guild: discord.Guild, message: str):
        """Send success level log message to log channel."""
        await self.log(guild, message, "success")
