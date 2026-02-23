"""
Message Cog - Metin mesajlarını dinler (naber vb.)
"""
import discord
from discord.ext import commands
from database import Database
from system.messageSystem import MessageSystem


class MessageCog(commands.Cog):
    """Metin mesajlarına tepki veren cog."""

    def __init__(self, bot: commands.Bot, db: Database):
        self.bot = bot
        self.db = db
        self.message_system = MessageSystem(bot, db)

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        """Her mesajda MessageSystem.handle çağrılır."""
        await self.message_system.handle(message)


async def setup(bot: commands.Bot, db: Database):
    """Cog'u bota yükler."""
    await bot.add_cog(MessageCog(bot, db))
