"""
Player Cog - Character registration commands
"""
import discord
from discord import app_commands
from discord.ext import commands
from database import Database
from system.playerSystem import PlayerSystem


class PlayerCog(commands.Cog):
    """Cog for player-related commands"""
    
    def __init__(self, bot: commands.Bot, db: Database):
        """
        Initialize PlayerCog with bot and database instances
        """
        self.bot = bot
        self.db = db
        self.player_system = PlayerSystem(bot, db)
    
    @app_commands.command(name="karakter_kayit", description="Karakter kaydı yap")
    async def character_register(self, interaction: discord.Interaction):
        """
        Slash command handler for character registration
        """
        await self.player_system.characterRegister(interaction)

    @app_commands.command(name="karakterim", description="Kayıtlı karakterinizin detaylarını gösterir")
    async def show_my_character(self, interaction: discord.Interaction):
        """
        Slash command handler for showing the user's registered character
        """
        await self.player_system.show_my_character(interaction)

    @app_commands.command(name="yetenek_agaci", description="Karakterinizin yetenek ağacını gösterir (karakter, ırk, sınıf yetenekleri)")
    async def show_skill_tree(self, interaction: discord.Interaction):
        """
        Slash command handler for showing the user's character skill tree
        """
        await self.player_system.show_skill_tree(interaction)

    @app_commands.command(name="envanter", description="Karakterinizin envanterini gösterir")
    async def show_inventory(self, interaction: discord.Interaction):
        """
        Slash command handler for showing the user's character inventory
        """
        await self.player_system.show_inventory(interaction)

    @app_commands.command(name="esya_kullan", description="Bir eşyayı kullanır (envanterden 1 adet düşer)")
    @app_commands.describe(item="Eşya ismi veya ID (envanterinizde olmalı)")
    async def item_use(self, interaction: discord.Interaction, item: str):
        """
        Slash command handler for using an item from the user's character inventory
        """
        await self.player_system.use_item(interaction, item)

    @app_commands.command(name="yetenek_ac", description="XP ve blocked yetenek koşullarına göre bir yetenek açar")
    @app_commands.describe(skill="Açmak istediğiniz skill ismi veya ID")
    async def unlock_skill(self, interaction: discord.Interaction, skill: str):
        """
        Slash command handler for unlocking a skill for the user's character
        """
        await self.player_system.unlock_skill(interaction, skill)


async def setup(bot: commands.Bot, db: Database):
    """
    Setup function for loading the cog
    """
    await bot.add_cog(PlayerCog(bot, db))
