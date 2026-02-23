"""
Admin Cog - Database and model management commands
"""
import discord
from discord import app_commands
from discord.ext import commands
from database import Database
from config import ADMIN_ROLE_ID
from system.adminSystem import AdminSystem


async def _admin_check(interaction: discord.Interaction) -> bool:
    """Slash command check: only admin can run the command."""
    if not interaction.user or not getattr(interaction.user, "guild", None) or not interaction.guild:
        return False
    member = interaction.user if isinstance(interaction.user, discord.Member) else interaction.guild.get_member(interaction.user.id)
    if not member:
        return False
    if member.guild_permissions.administrator:
        return True
    if ADMIN_ROLE_ID and ADMIN_ROLE_ID > 0:
        role = interaction.guild.get_role(ADMIN_ROLE_ID)
        if role and role in member.roles:
            return True
    return False


class AdminCog(commands.Cog):
    """Cog for admin-related commands"""
    
    def __init__(self, bot: commands.Bot, db: Database):
        """
        Initialize AdminCog with bot and database instances
        """
        self.bot = bot
        self.db = db
        self.admin_system = AdminSystem(bot, db)
    
    @app_commands.command(name="veritabani_olustur", description="Veritabanı tablolarını oluştur (Admin)")
    @app_commands.check(_admin_check)
    async def init_db(self, interaction: discord.Interaction):
        """
        Initialize database tables
        """
        await self.admin_system.init_database(interaction)
    
    @app_commands.command(name="irk_ekle", description="Yeni ırk ekle (Admin)")
    @app_commands.check(_admin_check)
    async def add_race(self, interaction: discord.Interaction):
        """
        Add a new race
        """
        await self.admin_system.add_race(interaction)
    
    @app_commands.command(name="irk_sil", description="Irk sil (Admin)")
    @app_commands.check(_admin_check)
    async def remove_race(self, interaction: discord.Interaction):
        """
        Remove a race
        """
        await self.admin_system.remove_race(interaction)
    
    @app_commands.command(name="sinif_ekle", description="Yeni sınıf ekle (Admin)")
    @app_commands.check(_admin_check)
    async def add_class(self, interaction: discord.Interaction):
        """
        Add a new class
        """
        await self.admin_system.add_class(interaction)
    
    @app_commands.command(name="sinif_sil", description="Sınıf sil (Admin)")
    @app_commands.check(_admin_check)
    async def remove_class(self, interaction: discord.Interaction):
        """
        Remove a class
        """
        await self.admin_system.remove_class(interaction)
    
    @app_commands.command(name="yetenek_ekle", description="Yeni yetenek ekle (Admin)")
    @app_commands.check(_admin_check)
    async def add_skill(self, interaction: discord.Interaction):
        """
        Add a new skill
        """
        await self.admin_system.add_skill(interaction)
    
    @app_commands.command(name="yetenek_sil", description="Yetenek sil (Admin)")
    @app_commands.check(_admin_check)
    async def remove_skill(self, interaction: discord.Interaction):
        """
        Remove a skill
        """
        await self.admin_system.remove_skill(interaction)
    
    @app_commands.command(name="esya_ekle", description="Yeni eşya ekle (Admin)")
    @app_commands.check(_admin_check)
    async def add_item(self, interaction: discord.Interaction):
        """
        Add a new item
        """
        await self.admin_system.add_item(interaction)
    
    @app_commands.command(name="esya_sil", description="Eşya sil (Admin)")
    @app_commands.check(_admin_check)
    async def remove_item(self, interaction: discord.Interaction):
        """
        Remove an item
        """
        await self.admin_system.remove_item(interaction)
    
    @app_commands.command(name="zanaat_ekle", description="Yeni zanaat ekle (Admin)")
    @app_commands.check(_admin_check)
    async def add_zanaat(self, interaction: discord.Interaction):
        """
        Add a new zanaat
        """
        await self.admin_system.add_zanaat(interaction)
    
    @app_commands.command(name="zanaat_sil", description="Zanaat sil (Admin)")
    @app_commands.check(_admin_check)
    async def remove_zanaat(self, interaction: discord.Interaction):
        """
        Remove a zanaat
        """
        await self.admin_system.remove_zanaat(interaction)
    
    @app_commands.command(name="irk_yetenek_ekle", description="Irka yetenek ekle (Admin)")
    @app_commands.check(_admin_check)
    async def add_race_skill(self, interaction: discord.Interaction):
        """
        Add a skill to a race
        """
        await self.admin_system.add_race_skill(interaction)
    
    @app_commands.command(name="irk_yetenek_sil", description="Irktan yetenek kaldır (Admin)")
    @app_commands.check(_admin_check)
    async def remove_race_skill(self, interaction: discord.Interaction):
        """
        Remove a skill from a race
        """
        await self.admin_system.remove_race_skill(interaction)
    
    @app_commands.command(name="esya_yetenek_ekle", description="Eşya-yetenek tablosuna ekle (Admin)")
    @app_commands.check(_admin_check)
    async def add_item_skill(self, interaction: discord.Interaction):
        """
        Add item-skill relation to junction table
        """
        await self.admin_system.add_item_skill(interaction)
    
    @app_commands.command(name="sinif_yetenek_ekle", description="Sınıf-yetenek tablosuna ekle (Admin)")
    @app_commands.check(_admin_check)
    async def add_class_skill(self, interaction: discord.Interaction):
        """
        Add class-skill relation (class, skill, optional blocked_skill)
        """
        await self.admin_system.add_class_skill(interaction)
    
    @app_commands.command(name="karakter_yetenek_ekle", description="Karakter-yetenek tablosuna ekle (Admin)")
    @app_commands.check(_admin_check)
    async def add_character_skill(self, interaction: discord.Interaction):
        """
        Add character-skill relation
        """
        await self.admin_system.add_character_skill(interaction)
    
    @app_commands.command(name="esya_yetenek_sil", description="Eşya-yetenek tablosundan kaldır (Admin)")
    @app_commands.check(_admin_check)
    async def remove_item_skill(self, interaction: discord.Interaction):
        await self.admin_system.remove_item_skill(interaction)
    
    @app_commands.command(name="sinif_yetenek_sil", description="Sınıf-yetenek tablosundan kaldır (Admin)")
    @app_commands.check(_admin_check)
    async def remove_class_skill(self, interaction: discord.Interaction):
        await self.admin_system.remove_class_skill(interaction)
    
    @app_commands.command(name="karakter_yetenek_sil", description="Karakter-yetenek tablosundan kaldır (Admin)")
    @app_commands.check(_admin_check)
    async def remove_character_skill(self, interaction: discord.Interaction):
        await self.admin_system.remove_character_skill(interaction)
    
    @app_commands.command(name="esya_listele", description="Tüm eşyaları listele (Admin)")
    @app_commands.check(_admin_check)
    async def list_items(self, interaction: discord.Interaction):
        """
        List all items
        """
        await self.admin_system.list_items(interaction)
    
    @app_commands.command(name="irk_listele", description="Tüm ırkları listele (Admin)")
    @app_commands.check(_admin_check)
    async def list_races(self, interaction: discord.Interaction):
        """
        List all races
        """
        await self.admin_system.list_races(interaction)
    
    @app_commands.command(name="sinif_listele", description="Tüm sınıfları listele (Admin)")
    @app_commands.check(_admin_check)
    async def list_classes(self, interaction: discord.Interaction):
        """
        List all classes
        """
        await self.admin_system.list_classes(interaction)
    
    @app_commands.command(name="yetenek_listele", description="Tüm yetenekleri listele (Admin)")
    @app_commands.check(_admin_check)
    async def list_skills(self, interaction: discord.Interaction):
        """
        List all skills
        """
        await self.admin_system.list_skills(interaction)
    
    @app_commands.command(name="zanaat_listele", description="Tüm zanaatları listele (Admin)")
    @app_commands.check(_admin_check)
    async def list_zanaatlar(self, interaction: discord.Interaction):
        """
        List all zanaatlar
        """
        await self.admin_system.list_zanaatlar(interaction)
    
    @app_commands.command(name="karakter_listele", description="Tüm karakterleri listele (Admin)")
    @app_commands.check(_admin_check)
    async def list_characters(self, interaction: discord.Interaction):
        """
        List all characters
        """
        await self.admin_system.list_characters(interaction)
    
    @app_commands.command(name="kullanici_listele", description="Tüm kullanıcıları listele (Admin)")
    @app_commands.check(_admin_check)
    async def list_users(self, interaction: discord.Interaction):
        """
        List all users
        """
        await self.admin_system.list_users(interaction)
    
    @app_commands.command(name="veritabani_test", description="Veritabanı test (Admin) - GEÇİCİ")
    @app_commands.check(_admin_check)
    async def test_db(self, interaction: discord.Interaction):
        """
        Test database existence and tables
        """
        await self.admin_system.test_database(interaction)
    
    @app_commands.command(name="esya_goster", description="Eşya detaylarını göster (Admin)")
    @app_commands.check(_admin_check)
    async def show_item(self, interaction: discord.Interaction):
        """
        Show item details
        """
        await self.admin_system.show_item(interaction)
    
    @app_commands.command(name="irk_goster", description="Irk detaylarını göster (Admin)")
    @app_commands.check(_admin_check)
    async def show_race(self, interaction: discord.Interaction):
        """
        Show race details
        """
        await self.admin_system.show_race(interaction)
    
    @app_commands.command(name="sinif_goster", description="Sınıf detaylarını göster (Admin)")
    @app_commands.check(_admin_check)
    async def show_class(self, interaction: discord.Interaction):
        """
        Show class details
        """
        await self.admin_system.show_class(interaction)
    
    @app_commands.command(name="yetenek_goster", description="Yetenek detaylarını göster (Admin)")
    @app_commands.check(_admin_check)
    async def show_skill(self, interaction: discord.Interaction):
        """
        Show skill details
        """
        await self.admin_system.show_skill(interaction)
    
    @app_commands.command(name="zanaat_goster", description="Zanaat detaylarını göster (Admin)")
    @app_commands.check(_admin_check)
    async def show_zanaat(self, interaction: discord.Interaction):
        """
        Show zanaat details
        """
        await self.admin_system.show_zanaat(interaction)
    
    @app_commands.command(name="karakter_goster", description="Karakter detaylarını göster (Admin)")
    @app_commands.check(_admin_check)
    async def show_character(self, interaction: discord.Interaction):
        """
        Show character details
        """
        await self.admin_system.show_character(interaction)
    
    @app_commands.command(name="kullanici_goster", description="Kullanıcı detaylarını göster (Admin)")
    @app_commands.check(_admin_check)
    async def show_user(self, interaction: discord.Interaction):
        """
        Show user details
        """
        await self.admin_system.show_user(interaction)
    
    @app_commands.command(name="karakter_odulu_ver", description="Karaktere XP veya stat ödülü ver (Admin)")
    @app_commands.check(_admin_check)
    async def give_character_reward(self, interaction: discord.Interaction):
        """
        Give XP or stat points to a character
        """
        await self.admin_system.give_character_reward(interaction)

    @app_commands.command(name="admin_envanter", description="Oyuncuya eşya ver veya envanterden eşya sil (Admin)")
    @app_commands.check(_admin_check)
    @app_commands.describe(
        action="Ver veya Sil",
        character="Karakter ismi veya ID",
        item="Eşya ismi veya ID",
        adet="Verilecek veya silinecek miktar (boş bırakılırsa 1)"
    )
    @app_commands.choices(action=[
        app_commands.Choice(name="Ver", value="give"),
        app_commands.Choice(name="Sil", value="remove"),
    ])
    async def admin_character_inventory(
        self,
        interaction: discord.Interaction,
        action: app_commands.Choice[str],
        character: str,
        item: str,
        adet: int = 1
    ):
        """
        Admin: give item to character or remove item from character inventory
        """
        await self.admin_system.admin_character_inventory(
            interaction, action.value, character, item, adet
        )


async def setup(bot: commands.Bot, db: Database):
    """
    Setup function for loading the cog
    """
    await bot.add_cog(AdminCog(bot, db))
