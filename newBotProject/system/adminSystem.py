"""
Admin System - Database and model management for admins
"""
import sqlite3
import discord
from discord.ext import commands
from database import Database
from system.discordSystem import DiscordMessenger
from config import ADMIN_ROLE_ID
from controller.raceController import RaceController
from controller.classController import ClassController
from controller.skillcontroller import SkillController
from controller.itemController import ItemController
from controller.zanaatController import ZanaatController
from controller.characterController import CharacterController
from controller.userController import UserController
from controller.characterEnvanterController import CharacterEnvanterController


class AdminSystem:
    """Admin system for database and model management"""
    
    def __init__(self, bot: commands.Bot, db: Database):
        """
        Initialize AdminSystem with bot and database instances
        """
        self.bot = bot
        self.db = db
        self.messenger = DiscordMessenger(bot)
        self.race_controller = RaceController(db)
        self.class_controller = ClassController(db)
        self.skill_controller = SkillController(db)
        self.item_controller = ItemController(db)
        self.zanaat_controller = ZanaatController(db)
        self.character_controller = CharacterController(db)
        self.user_controller = UserController(db)
        self.character_envanter_controller = CharacterEnvanterController(db)
    
    def is_admin(self, member: discord.Member) -> bool:
        """
        Check if member has admin permissions
        Returns: bool - True if admin, False otherwise
        """
        if not member or not member.guild:
            return False
        
        if member.guild_permissions.administrator:
            return True
        
        if ADMIN_ROLE_ID and ADMIN_ROLE_ID > 0:
            admin_role = member.guild.get_role(ADMIN_ROLE_ID)
            if admin_role and admin_role in member.roles:
                return True
        
        return False
    
    async def init_database(self, interaction: discord.Interaction):
        """
        Initialize database tables (Admin only)
        Returns: None (async function)
        """
        await interaction.response.defer(ephemeral=True)
        try:
            self.db.create_tables()
            # Denetmen kategorisi, log ve bot komut kanallarını oluştur (sadece ADMIN rolü okuyabilir)
            if getattr(self.bot, "logger", None):
                await self.bot.logger.start(interaction.guild)
                await self.bot.logger.success(
                    interaction.guild,
                    "Veritabanı tabloları oluşturuldu. Denetmen kategorisi ve log / bot komut kanalları hazır."
                )
            await interaction.followup.send(
                "✅ Veritabanı tabloları başarıyla oluşturuldu!",
                ephemeral=True
            )
        except Exception as e:
            await interaction.followup.send(
                f"❌ Veritabanı tabloları oluşturulurken hata: {str(e)}",
                ephemeral=True
            )
    
    async def add_race(self, interaction: discord.Interaction):
        """
        Add a new race (Admin only)
        Collects: name, description, base_güc, base_hız, base_dayanıklılık, base_mana_deposu, base_zeka, base_büyü_gücü, base_şans
        Uses two modals due to Discord's 5 field limit
        Returns: None (async function)
        """
        # Second modal: base_mana_deposu, base_zeka, base_büyü_gücü, base_şans (4 fields)
        class SecondRaceModal(discord.ui.Modal, title="Yeni Irk Ekle - 2/2"):
            base_mana_deposu = discord.ui.TextInput(
                label="Temel Mana Deposu",
                placeholder="0",
                required=True,
                max_length=10
            )
            base_zeka = discord.ui.TextInput(
                label="Temel Zeka",
                placeholder="5",
                required=True,
                max_length=10
            )
            base_büyü_gücü = discord.ui.TextInput(
                label="Temel Büyü Gücü",
                placeholder="5",
                required=True,
                max_length=10
            )
            base_şans = discord.ui.TextInput(
                label="Temel Şans",
                placeholder="5",
                required=True,
                max_length=10
            )
            
            def __init__(self, admin_system, first_modal_data):
                super().__init__()
                self.admin_system = admin_system
                self.first_modal_data = first_modal_data
            
            async def on_submit(self, interaction: discord.Interaction):
                await interaction.response.defer()
                input_data_2 = {
                    "base_mana_deposu": self.base_mana_deposu.value,
                    "base_zeka": self.base_zeka.value,
                    "base_büyü_gücü": self.base_büyü_gücü.value,
                    "base_şans": self.base_şans.value
                }
                
                # Merge data from both modals
                try:
                    race_data = {
                        "name": self.first_modal_data["name"],
                        "description": self.first_modal_data.get("description", ""),
                        "base_güc": int(self.first_modal_data["base_güc"]),
                        "base_hız": int(self.first_modal_data["base_hız"]),
                        "base_dayanıklılık": int(self.first_modal_data["base_dayanıklılık"]),
                        "base_mana_deposu": int(input_data_2["base_mana_deposu"]),
                        "base_zeka": int(input_data_2["base_zeka"]),
                        "base_büyü_gücü": int(input_data_2["base_büyü_gücü"]),
                        "base_şans": int(input_data_2["base_şans"])
                    }
                except ValueError as e:
                    await interaction.followup.send(
                        f"❌ Stat değerleri sayı olmalıdır: {str(e)}",
                        ephemeral=True
                    )
                    return
                
                if self.admin_system.race_controller.get_race_id_by_name(race_data.get("name", "")):
                    await interaction.followup.send(
                        f"❌ '{race_data.get('name', '')}' isminde bir ırk zaten kayıtlı. Farklı bir isim kullanın.",
                        ephemeral=True
                    )
                    return
                
                # Create race using controller
                try:
                    race = self.admin_system.race_controller.create_race(race_data)
                    if race:
                        await interaction.followup.send(
                            f"✅ Irk '{race_data['name']}' başarıyla eklendi! (ID: {race.id})",
                            ephemeral=True
                        )
                    else:
                        await interaction.followup.send(
                            "❌ Irk eklenirken bir hata oluştu.",
                            ephemeral=True
                        )
                except Exception as e:
                    await interaction.followup.send(
                        f"❌ Irk eklenirken hata: {str(e)}",
                        ephemeral=True
                    )
        
        # Button view to show second modal
        class SecondModalButton(discord.ui.View):
            def __init__(self, admin_system, first_modal_data):
                super().__init__(timeout=300)
                self.admin_system = admin_system
                self.first_modal_data = first_modal_data
            
            @discord.ui.button(label="İkinci Aşamaya Geç", style=discord.ButtonStyle.primary)
            async def show_second_modal(self, interaction: discord.Interaction, button: discord.ui.Button):
                second_modal = SecondRaceModal(self.admin_system, self.first_modal_data)
                await interaction.response.send_modal(second_modal)
                self.stop()
        
        # First modal: name, description, base_güc, base_hız, base_dayanıklılık (5 fields)
        class FirstRaceModal(discord.ui.Modal, title="Yeni Irk Ekle - 1/2"):
            name = discord.ui.TextInput(
                label="Irk İsmi",
                placeholder="Örn: İnsan",
                required=True,
                max_length=100
            )
            description = discord.ui.TextInput(
                label="Irk Açıklaması",
                placeholder="Irk hakkında açıklama...",
                required=False,
                max_length=2000,
                style=discord.TextStyle.paragraph
            )
            base_güc = discord.ui.TextInput(
                label="Temel Güç",
                placeholder="0",
                required=True,
                max_length=10
            )
            base_hız = discord.ui.TextInput(
                label="Temel Hız",
                placeholder="0",
                required=True,
                max_length=10
            )
            base_dayanıklılık = discord.ui.TextInput(
                label="Temel Dayanıklılık",
                placeholder="0",
                required=True,
                max_length=10
            )
            
            def __init__(self, admin_system):
                super().__init__()
                self.admin_system = admin_system
            
            async def on_submit(self, interaction: discord.Interaction):
                await interaction.response.defer(ephemeral=True)
                input_data_1 = {
                    "name": self.name.value,
                    "description": self.description.value,
                    "base_güc": self.base_güc.value,
                    "base_hız": self.base_hız.value,
                    "base_dayanıklılık": self.base_dayanıklılık.value
                }
                
                # Show button to continue to second modal
                button_view = SecondModalButton(self.admin_system, input_data_1)
                await interaction.followup.send(
                    "✅ İlk aşama tamamlandı! İkinci aşamaya geçmek için butona tıklayın.",
                    view=button_view,
                    ephemeral=True
                )
        
        # Show first modal
        first_modal = FirstRaceModal(self)
        await interaction.response.send_modal(first_modal)
    
    async def remove_race(self, interaction: discord.Interaction):
        """
        Remove a race (Admin only)
        Returns: None (async function)
        """
        field_names = ["race_identifier"]
        field_labels = ["Irk İsmi veya ID"]
        field_placeholders = ["Örn: İnsan veya 1"]
        field_required = [True]
        
        input_data = await self.messenger.collect_dynamic_input(
            interaction=interaction,
            title="Irk Sil",
            field_names=field_names,
            field_labels=field_labels,
            field_placeholders=field_placeholders,
            field_required=field_required
        )
        
        if not input_data:
            return
        
        identifier = input_data["race_identifier"].strip()
        
        # Try to parse as ID first, then try name
        race_id = None
        try:
            race_id = int(identifier)
        except ValueError:
            race_id = self.race_controller.get_race_id_by_name(identifier)
        
        if not race_id:
            await interaction.followup.send(
                f"❌ '{identifier}' isimli veya ID'li bir ırk bulunamadı.",
                ephemeral=True
            )
            return
        
        try:
            success = self.race_controller.delete_race(race_id)
            if success:
                await interaction.followup.send(
                    f"✅ Irk (ID: {race_id}) başarıyla silindi!",
                    ephemeral=True
                )
            else:
                await interaction.followup.send(
                    "❌ Irk silinirken bir hata oluştu.",
                    ephemeral=True
                )
        except Exception as e:
            await interaction.followup.send(
                f"❌ Irk silinirken hata: {str(e)}",
                ephemeral=True
            )
    
    async def add_class(self, interaction: discord.Interaction):
        """
        Add a new class (Admin only)
        Collects: name, description
        Returns: None (async function)
        """
        field_names = ["name", "description"]
        field_labels = ["Sınıf İsmi", "Sınıf Açıklaması"]
        field_placeholders = ["Örn: Büyücü", "Sınıf hakkında açıklama..."]
        field_required = [True, False]
        
        input_data = await self.messenger.collect_dynamic_input(
            interaction=interaction,
            title="Yeni Sınıf Ekle",
            field_names=field_names,
            field_labels=field_labels,
            field_placeholders=field_placeholders,
            field_required=field_required
        )
        
        if not input_data:
            return
        
        class_data = {
            "name": input_data["name"],
            "description": input_data.get("description", "")
        }
        
        if self.class_controller.get_class_id_by_name(class_data.get("name", "")):
            await interaction.followup.send(
                f"❌ '{class_data.get('name', '')}' isminde bir sınıf zaten kayıtlı. Farklı bir isim kullanın.",
                ephemeral=True
            )
            return
        
        try:
            class_obj = self.class_controller.create_class(class_data)
            if class_obj:
                await interaction.followup.send(
                    f"✅ Sınıf '{class_data['name']}' başarıyla eklendi! (ID: {class_obj.id})",
                    ephemeral=True
                )
            else:
                await interaction.followup.send(
                    "❌ Sınıf eklenirken bir hata oluştu.",
                    ephemeral=True
                )
        except Exception as e:
            await interaction.followup.send(
                f"❌ Sınıf eklenirken hata: {str(e)}",
                ephemeral=True
            )
    
    async def remove_class(self, interaction: discord.Interaction):
        """
        Remove a class (Admin only)
        Returns: None (async function)
        """
        field_names = ["class_identifier"]
        field_labels = ["Sınıf İsmi veya ID"]
        field_placeholders = ["Örn: Büyücü veya 1"]
        field_required = [True]
        
        input_data = await self.messenger.collect_dynamic_input(
            interaction=interaction,
            title="Sınıf Sil",
            field_names=field_names,
            field_labels=field_labels,
            field_placeholders=field_placeholders,
            field_required=field_required
        )
        
        if not input_data:
            return
        
        identifier = input_data["class_identifier"].strip()
        
        # Try to parse as ID first, then try name
        class_id = None
        try:
            class_id = int(identifier)
        except ValueError:
            class_id = self.class_controller.get_class_id_by_name(identifier)
        
        if not class_id:
            await interaction.followup.send(
                f"❌ '{identifier}' isimli veya ID'li bir sınıf bulunamadı.",
                ephemeral=True
            )
            return
        
        try:
            success = self.class_controller.delete_class(class_id)
            if success:
                await interaction.followup.send(
                    f"✅ Sınıf (ID: {class_id}) başarıyla silindi!",
                    ephemeral=True
                )
            else:
                await interaction.followup.send(
                    "❌ Sınıf silinirken bir hata oluştu.",
                    ephemeral=True
                )
        except Exception as e:
            await interaction.followup.send(
                f"❌ Sınıf silinirken hata: {str(e)}",
                ephemeral=True
            )
    
    async def add_skill(self, interaction: discord.Interaction):
        """
        Add a new skill (Admin only)
        Collects: name, description, min_version, max_version, xp
        Returns: None (async function)
        """
        field_names = ["name", "description", "min_version", "max_version", "xp"]
        field_labels = ["Skill İsmi", "Skill Açıklaması", "Min Versiyon", "Max Versiyon", "XP"]
        field_placeholders = ["Örn: Ateş Topu", "Skill hakkında açıklama...", "1.0", "2.0", "100"]
        field_required = [True, False, False, False, True]
        
        input_data = await self.messenger.collect_dynamic_input(
            interaction=interaction,
            title="Yeni Skill Ekle",
            field_names=field_names,
            field_labels=field_labels,
            field_placeholders=field_placeholders,
            field_required=field_required
        )
        
        if not input_data:
            return
        
        # Validate and convert xp to integer
        try:
            skill_data = {
                "name": input_data["name"],
                "description": input_data.get("description", ""),
                "min_version": input_data.get("min_version", ""),
                "max_version": input_data.get("max_version", ""),
                "xp": int(input_data["xp"])
            }
        except ValueError:
            await interaction.followup.send(
                "❌ XP değeri sayı olmalıdır.",
                ephemeral=True
            )
            return
        
        if self.skill_controller.get_skill_id_by_name(skill_data.get("name", "")):
            await interaction.followup.send(
                f"❌ '{skill_data.get('name', '')}' isminde bir skill zaten kayıtlı. Farklı bir isim kullanın.",
                ephemeral=True
            )
            return
        
        try:
            skill = self.skill_controller.create_skill(skill_data)
            if skill:
                await interaction.followup.send(
                    f"✅ Skill '{skill_data['name']}' başarıyla eklendi! (ID: {skill.id})",
                    ephemeral=True
                )
            else:
                await interaction.followup.send(
                    "❌ Skill eklenirken bir hata oluştu.",
                    ephemeral=True
                )
        except Exception as e:
            await interaction.followup.send(
                f"❌ Skill eklenirken hata: {str(e)}",
                ephemeral=True
            )
    
    async def remove_skill(self, interaction: discord.Interaction):
        """
        Remove a skill (Admin only)
        Returns: None (async function)
        """
        field_names = ["skill_identifier"]
        field_labels = ["Skill İsmi veya ID"]
        field_placeholders = ["Örn: Ateş Topu veya 1"]
        field_required = [True]
        
        input_data = await self.messenger.collect_dynamic_input(
            interaction=interaction,
            title="Skill Sil",
            field_names=field_names,
            field_labels=field_labels,
            field_placeholders=field_placeholders,
            field_required=field_required
        )
        
        if not input_data:
            return
        
        identifier = input_data["skill_identifier"].strip()
        
        # Try to parse as ID first, then try name
        skill_id = None
        try:
            skill_id = int(identifier)
        except ValueError:
            skill_id = self.skill_controller.get_skill_id_by_name(identifier)
        
        if not skill_id:
            await interaction.followup.send(
                f"❌ '{identifier}' isimli veya ID'li bir skill bulunamadı.",
                ephemeral=True
            )
            return
        
        try:
            success = self.skill_controller.delete_skill(skill_id)
            if success:
                await interaction.followup.send(
                    f"✅ Skill (ID: {skill_id}) başarıyla silindi!",
                    ephemeral=True
                )
            else:
                await interaction.followup.send(
                    "❌ Skill silinirken bir hata oluştu.",
                    ephemeral=True
                )
        except Exception as e:
            await interaction.followup.send(
                f"❌ Skill silinirken hata: {str(e)}",
                ephemeral=True
            )
    
    async def add_item(self, interaction: discord.Interaction):
        """
        Add a new item (Admin only)
        Collects: name, description
        Returns: None (async function)
        """
        # Collect input for item
        field_names = ["name", "description"]
        field_labels = ["Item İsmi", "Item Açıklaması"]
        field_placeholders = ["Örn: Kılıç", "Item hakkında açıklama..."]
        field_required = [True, False]
        
        input_data = await self.messenger.collect_dynamic_input(
            interaction=interaction,
            title="Yeni Item Ekle",
            field_names=field_names,
            field_labels=field_labels,
            field_placeholders=field_placeholders,
            field_required=field_required
        )
        if not input_data:
            return
        
        item_data = {
            "name": input_data["name"],
            "description": input_data.get("description", "")
        }
        if self.item_controller.get_item_id_by_name(item_data.get("name", "")):
            await interaction.followup.send(
                f"❌ '{item_data.get('name', '')}' isminde bir item zaten kayıtlı. Farklı bir isim kullanın.",
                ephemeral=True
            )
            return
        
        try:
            item = self.item_controller.create_item(item_data)
            if item:
                await interaction.followup.send(
                    f"✅ Item '{item_data['name']}' başarıyla eklendi! (ID: {item.id})",
                    ephemeral=True
                )
            else:
                await interaction.followup.send(
                    "❌ Item eklenirken bir hata oluştu.",
                    ephemeral=True
                )
        except Exception as e:
            await interaction.followup.send(
                f"❌ Item eklenirken hata: {str(e)}",
                ephemeral=True
            )
    
    async def remove_item(self, interaction: discord.Interaction):
        """
        Remove an item (Admin only)
        Returns: None (async function)
        """
        field_names = ["item_identifier"]
        field_labels = ["Item İsmi veya ID"]
        field_placeholders = ["Örn: Kılıç veya 1"]
        field_required = [True]
        
        input_data = await self.messenger.collect_dynamic_input(
            interaction=interaction,
            title="Item Sil",
            field_names=field_names,
            field_labels=field_labels,
            field_placeholders=field_placeholders,
            field_required=field_required
        )
        
        if not input_data:
            return
        
        identifier = input_data["item_identifier"].strip()
        
        # Try to parse as ID first, then try name
        item_id = None
        try:
            item_id = int(identifier)
        except ValueError:
            item_id = self.item_controller.get_item_id_by_name(identifier)
        
        if not item_id:
            await interaction.followup.send(
                f"❌ '{identifier}' isimli veya ID'li bir item bulunamadı.",
                ephemeral=True
            )
            return
        
        try:
            success = self.item_controller.delete_item(item_id)
            if success:
                await interaction.followup.send(
                    f"✅ Item (ID: {item_id}) başarıyla silindi!",
                    ephemeral=True
                )
            else:
                await interaction.followup.send(
                    "❌ Item silinirken bir hata oluştu.",
                    ephemeral=True
                )
        except Exception as e:
            await interaction.followup.send(
                f"❌ Item silinirken hata: {str(e)}",
                ephemeral=True
            )
    
    async def add_zanaat(self, interaction: discord.Interaction):
        """
        Add a new zanaat (Admin only)
        Collects: name
        Returns: None (async function)
        """
        field_names = ["name"]
        field_labels = ["Zanaat İsmi"]
        field_placeholders = ["Örn: Klan Lideri"]
        field_required = [True]
        
        input_data = await self.messenger.collect_dynamic_input(
            interaction=interaction,
            title="Yeni Zanaat Ekle",
            field_names=field_names,
            field_labels=field_labels,
            field_placeholders=field_placeholders,
            field_required=field_required
        )
        
        if not input_data:
            return
        
        zanaat_data = {
            "name": input_data["name"]
        }
        
        try:
            zanaat = self.zanaat_controller.create_zanaat(zanaat_data)
            if zanaat:
                await interaction.followup.send(
                    f"✅ Zanaat '{zanaat_data['name']}' başarıyla eklendi! (ID: {zanaat.id})",
                    ephemeral=True
                )
            else:
                await interaction.followup.send(
                    "❌ Zanaat eklenirken bir hata oluştu.",
                    ephemeral=True
                )
        except Exception as e:
            await interaction.followup.send(
                f"❌ Zanaat eklenirken hata: {str(e)}",
                ephemeral=True
            )
    
    async def remove_zanaat(self, interaction: discord.Interaction):
        """
        Remove a zanaat (Admin only)
        Returns: None (async function)
        """
        field_names = ["zanaat_identifier"]
        field_labels = ["Zanaat İsmi veya ID"]
        field_placeholders = ["Örn: Klan Lideri veya 1"]
        field_required = [True]
        
        input_data = await self.messenger.collect_dynamic_input(
            interaction=interaction,
            title="Zanaat Sil",
            field_names=field_names,
            field_labels=field_labels,
            field_placeholders=field_placeholders,
            field_required=field_required
        )
        
        if not input_data:
            return
        
        identifier = input_data["zanaat_identifier"].strip()
        
        # Try to parse as ID first, then try name
        zanaat_id = None
        try:
            zanaat_id = int(identifier)
        except ValueError:
            zanaat_id = self.zanaat_controller.get_zanaat_id_by_name(identifier)
        
        if not zanaat_id:
            await interaction.followup.send(
                f"❌ '{identifier}' isimli veya ID'li bir zanaat bulunamadı.",
                ephemeral=True
            )
            return
        
        try:
            success = self.zanaat_controller.delete_zanaat(zanaat_id)
            if success:
                await interaction.followup.send(
                    f"✅ Zanaat (ID: {zanaat_id}) başarıyla silindi!",
                    ephemeral=True
                )
            else:
                await interaction.followup.send(
                    "❌ Zanaat silinirken bir hata oluştu.",
                    ephemeral=True
                )
        except Exception as e:
            await interaction.followup.send(
                f"❌ Zanaat silinirken hata: {str(e)}",
                ephemeral=True
            )
    
    async def add_race_skill(self, interaction: discord.Interaction):
        """
        Add a row to race_skills: race + skill + optional blocked_skill (Admin only).
        All params as name or ID; resolved to ID and verified to exist in race/skill tables.
        Returns: None (async function)
        """
        field_names = ["race_identifier", "skill_identifier", "blocked_skill_identifier"]
        field_labels = ["Irk İsmi veya ID", "Skill İsmi veya ID", "Blocked Skill İsmi veya ID (opsiyonel)"]
        field_placeholders = ["Örn: İnsan veya 1", "Örn: Ateş Topu veya 1", "Boş bırakılabilir"]
        field_required = [True, True, False]
        
        input_data = await self.messenger.collect_dynamic_input(
            interaction=interaction,
            title="Irk-Skill Ekle",
            field_names=field_names,
            field_labels=field_labels,
            field_placeholders=field_placeholders,
            field_required=field_required
        )
        
        if not input_data:
            return
        
        race_identifier = input_data["race_identifier"].strip()
        skill_identifier = input_data["skill_identifier"].strip()
        blocked_identifier = input_data.get("blocked_skill_identifier", "").strip()
        blocked_skill = None
        
        race_id = None
        try:
            race_id = int(race_identifier)
        except ValueError:
            race_id = self.race_controller.get_race_id_by_name(race_identifier)
        if not race_id:
            await interaction.followup.send(
                f"❌ '{race_identifier}' isimli veya ID'li bir ırk bulunamadı.",
                ephemeral=True
            )
            return
        race = self.race_controller.get_race_by_id(race_id)
        if not race:
            await interaction.followup.send(
                f"❌ Verilen ırk (ID: {race_id}) race tablosunda bulunamadı.",
                ephemeral=True
            )
            return
        
        skill_id = None
        try:
            skill_id = int(skill_identifier)
        except ValueError:
            skill_id = self.skill_controller.get_skill_id_by_name(skill_identifier)
        if not skill_id:
            await interaction.followup.send(
                f"❌ '{skill_identifier}' isimli veya ID'li bir skill bulunamadı.",
                ephemeral=True
            )
            return
        skill = self.skill_controller.get_skill_by_id(skill_id)
        if not skill:
            await interaction.followup.send(
                f"❌ Verilen skill (ID: {skill_id}) skill tablosunda bulunamadı.",
                ephemeral=True
            )
            return
        
        blocked_skill_id = None
        if blocked_identifier:
            try:
                blocked_skill_id = int(blocked_identifier)
            except ValueError:
                blocked_skill_id = self.skill_controller.get_skill_id_by_name(blocked_identifier)
            if not blocked_skill_id:
                await interaction.followup.send(
                    f"❌ '{blocked_identifier}' isimli veya ID'li bir blocked skill bulunamadı.",
                    ephemeral=True
                )
                return
            blocked_skill = self.skill_controller.get_skill_by_id(blocked_skill_id)
            if not blocked_skill:
                await interaction.followup.send(
                    f"❌ Verilen blocked skill (ID: {blocked_skill_id}) skill tablosunda bulunamadı.",
                    ephemeral=True
                )
                return
        
        try:
            success = self.race_controller.add_skill_to_race(race_id, skill_id, blocked_skill_id)
            if success:
                blocked_str = f", blocked: **{blocked_skill.name}**" if blocked_skill else ""
                await interaction.followup.send(
                    f"✅ Irk **{race.name}** (ID: {race_id}) – skill **{skill.name}** (ID: {skill_id}){blocked_str} race_skills tablosuna eklendi.",
                    ephemeral=True
                )
            else:
                await interaction.followup.send(
                    "❌ Irk-skill eklenirken bir hata oluştu.",
                    ephemeral=True
                )
        except sqlite3.IntegrityError:
            await interaction.followup.send(
                "❌ Bu (ırk, skill) eşleşmesi zaten tabloda mevcut.",
                ephemeral=True
            )
        except Exception as e:
            await interaction.followup.send(
                f"❌ Irk-skill eklenirken hata: {str(e)}",
                ephemeral=True
            )
    
    async def add_item_skill(self, interaction: discord.Interaction):
        """
        Add a skill to an item - fill item_skills junction table (Admin only)
        Collects: item_identifier (name or ID), skill_identifier (name or ID)
        Returns: None (async function)
        """
        field_names = ["item_identifier", "skill_identifier"]
        field_labels = ["Item İsmi veya ID", "Skill İsmi veya ID"]
        field_placeholders = ["Örn: Kılıç veya 1", "Örn: Kesme veya 1"]
        field_required = [True, True]
        
        input_data = await self.messenger.collect_dynamic_input(
            interaction=interaction,
            title="Item-Skill Ekle",
            field_names=field_names,
            field_labels=field_labels,
            field_placeholders=field_placeholders,
            field_required=field_required
        )
        
        if not input_data:
            return
        
        item_identifier = input_data["item_identifier"].strip()
        skill_identifier = input_data["skill_identifier"].strip()
        
        item_id = None
        try:
            item_id = int(item_identifier)
        except ValueError:
            item_id = self.item_controller.get_item_id_by_name(item_identifier)
        if not item_id:
            await interaction.followup.send(
                f"❌ '{item_identifier}' isimli veya ID'li bir item bulunamadı.",
                ephemeral=True
            )
            return
        item = self.item_controller.get_item_by_id(item_id)
        if not item:
            await interaction.followup.send(
                f"❌ Item (ID: {item_id}) veritabanında bulunamadı.",
                ephemeral=True
            )
            return
        
        skill_id = None
        try:
            skill_id = int(skill_identifier)
        except ValueError:
            skill_id = self.skill_controller.get_skill_id_by_name(skill_identifier)
        if not skill_id:
            await interaction.followup.send(
                f"❌ '{skill_identifier}' isimli veya ID'li bir skill bulunamadı.",
                ephemeral=True
            )
            return
        skill = self.skill_controller.get_skill_by_id(skill_id)
        if not skill:
            await interaction.followup.send(
                f"❌ Skill (ID: {skill_id}) veritabanında bulunamadı.",
                ephemeral=True
            )
            return
        
        try:
            self.db.execute(
                "INSERT INTO item_skills (item_id, skill_id) VALUES (?, ?)",
                (item_id, skill_id)
            )
            await interaction.followup.send(
                f"✅ Item **{item.name}** (ID: {item_id}) ile skill **{skill.name}** (ID: {skill_id}) eşleşmesi tabloya eklendi.",
                ephemeral=True
            )
        except sqlite3.IntegrityError:
            await interaction.followup.send(
                "❌ Bu item-skill eşleşmesi zaten tabloda mevcut.",
                ephemeral=True
            )
        except Exception as e:
            await interaction.followup.send(
                f"❌ Item-skill eklenirken hata: {str(e)}",
                ephemeral=True
            )
    
    async def add_character_skill(self, interaction: discord.Interaction):
        """
        Add a row to character_skills: character + skill (Admin only).
        Character and skill as name or ID; both verified to exist.
        Returns: None (async function)
        """
        field_names = ["character_identifier", "skill_identifier"]
        field_labels = ["Karakter İsmi veya ID", "Skill İsmi veya ID"]
        field_placeholders = ["Örn: Aragorn veya 1", "Örn: Ateş Topu veya 1"]
        field_required = [True, True]
        
        input_data = await self.messenger.collect_dynamic_input(
            interaction=interaction,
            title="Karakter-Skill Ekle",
            field_names=field_names,
            field_labels=field_labels,
            field_placeholders=field_placeholders,
            field_required=field_required
        )
        
        if not input_data:
            return
        
        character_identifier = input_data["character_identifier"].strip()
        skill_identifier = input_data["skill_identifier"].strip()
        
        character_id = None
        try:
            character_id = int(character_identifier)
        except ValueError:
            char = self.character_controller.get_character_by_name(character_identifier)
            if char:
                character_id = char.id
        if not character_id:
            await interaction.followup.send(
                f"❌ '{character_identifier}' isimli veya ID'li bir karakter bulunamadı.",
                ephemeral=True
            )
            return
        character = self.character_controller.get_character_by_id(character_id)
        if not character:
            await interaction.followup.send(
                f"❌ Verilen karakter (ID: {character_id}) characters tablosunda bulunamadı.",
                ephemeral=True
            )
            return
        
        skill_id = None
        try:
            skill_id = int(skill_identifier)
        except ValueError:
            skill_id = self.skill_controller.get_skill_id_by_name(skill_identifier)
        if not skill_id:
            await interaction.followup.send(
                f"❌ '{skill_identifier}' isimli veya ID'li bir skill bulunamadı.",
                ephemeral=True
            )
            return
        skill = self.skill_controller.get_skill_by_id(skill_id)
        if not skill:
            await interaction.followup.send(
                f"❌ Verilen skill (ID: {skill_id}) skill tablosunda bulunamadı.",
                ephemeral=True
            )
            return
        
        try:
            success = self.character_controller.add_skill_to_character(character_id, skill_id)
            if success:
                await interaction.followup.send(
                    f"✅ Karakter **{character.name}** (ID: {character_id}) – skill **{skill.name}** (ID: {skill_id}) character_skills tablosuna eklendi.",
                    ephemeral=True
                )
            else:
                await interaction.followup.send(
                    "❌ Bu (karakter, skill) eşleşmesi zaten tabloda mevcut veya eklenirken hata oluştu.",
                    ephemeral=True
                )
        except sqlite3.IntegrityError:
            await interaction.followup.send(
                "❌ Bu (karakter, skill) eşleşmesi zaten tabloda mevcut.",
                ephemeral=True
            )
        except Exception as e:
            await interaction.followup.send(
                f"❌ Karakter-skill eklenirken hata: {str(e)}",
                ephemeral=True
            )
    
    async def remove_item_skill(self, interaction: discord.Interaction):
        """Remove item-skill relation (Admin only). Two identifiers (name or ID)."""
        field_names = ["item_identifier", "skill_identifier"]
        field_labels = ["Item İsmi veya ID", "Skill İsmi veya ID"]
        field_placeholders = ["Örn: Kılıç veya 1", "Örn: Kesme veya 1"]
        field_required = [True, True]
        input_data = await self.messenger.collect_dynamic_input(
            interaction=interaction, title="Item-Skill Kaldır",
            field_names=field_names, field_labels=field_labels,
            field_placeholders=field_placeholders, field_required=field_required
        )
        if not input_data:
            return
        item_identifier = input_data["item_identifier"].strip()
        skill_identifier = input_data["skill_identifier"].strip()
        item_id = None
        try:
            item_id = int(item_identifier)
        except ValueError:
            item_id = self.item_controller.get_item_id_by_name(item_identifier)
        if not item_id or not self.item_controller.get_item_by_id(item_id):
            await interaction.followup.send(
                f"❌ '{item_identifier}' isimli veya ID'li bir item bulunamadı.",
                ephemeral=True
            )
            return
        skill_id = None
        try:
            skill_id = int(skill_identifier)
        except ValueError:
            skill_id = self.skill_controller.get_skill_id_by_name(skill_identifier)
        if not skill_id or not self.skill_controller.get_skill_by_id(skill_id):
            await interaction.followup.send(
                f"❌ '{skill_identifier}' isimli veya ID'li bir skill bulunamadı.",
                ephemeral=True
            )
            return
        success = self.item_controller.remove_skill_from_item(item_id, skill_id)
        if success:
            await interaction.followup.send(
                f"✅ Item (ID: {item_id}) – skill (ID: {skill_id}) item_skills tablosundan kaldırıldı.",
                ephemeral=True
            )
        else:
            await interaction.followup.send(
                "❌ Bu (item, skill) eşleşmesi tabloda bulunamadı veya kaldırılırken hata oluştu.",
                ephemeral=True
            )
    
    async def remove_class_skill(self, interaction: discord.Interaction):
        """Remove class-skill relation (Admin only). Two identifiers (name or ID)."""
        field_names = ["class_identifier", "skill_identifier"]
        field_labels = ["Sınıf İsmi veya ID", "Skill İsmi veya ID"]
        field_placeholders = ["Örn: Büyücü veya 1", "Örn: Ateş Topu veya 1"]
        field_required = [True, True]
        input_data = await self.messenger.collect_dynamic_input(
            interaction=interaction, title="Class-Skill Kaldır",
            field_names=field_names, field_labels=field_labels,
            field_placeholders=field_placeholders, field_required=field_required
        )
        if not input_data:
            return
        class_identifier = input_data["class_identifier"].strip()
        skill_identifier = input_data["skill_identifier"].strip()
        class_id = None
        try:
            class_id = int(class_identifier)
        except ValueError:
            class_id = self.class_controller.get_class_id_by_name(class_identifier)
        if not class_id or not self.class_controller.get_class_by_id(class_id):
            await interaction.followup.send(
                f"❌ '{class_identifier}' isimli veya ID'li bir sınıf bulunamadı.",
                ephemeral=True
            )
            return
        skill_id = None
        try:
            skill_id = int(skill_identifier)
        except ValueError:
            skill_id = self.skill_controller.get_skill_id_by_name(skill_identifier)
        if not skill_id or not self.skill_controller.get_skill_by_id(skill_id):
            await interaction.followup.send(
                f"❌ '{skill_identifier}' isimli veya ID'li bir skill bulunamadı.",
                ephemeral=True
            )
            return
        success = self.class_controller.remove_skill_from_class(class_id, skill_id)
        if success:
            await interaction.followup.send(
                f"✅ Sınıf (ID: {class_id}) – skill (ID: {skill_id}) class_skills tablosundan kaldırıldı.",
                ephemeral=True
            )
        else:
            await interaction.followup.send(
                "❌ Bu (sınıf, skill) eşleşmesi tabloda bulunamadı veya kaldırılırken hata oluştu.",
                ephemeral=True
            )
    
    async def remove_character_skill(self, interaction: discord.Interaction):
        """Remove character-skill relation (Admin only). Two identifiers (name or ID)."""
        field_names = ["character_identifier", "skill_identifier"]
        field_labels = ["Karakter İsmi veya ID", "Skill İsmi veya ID"]
        field_placeholders = ["Örn: Aragorn veya 1", "Örn: Ateş Topu veya 1"]
        field_required = [True, True]
        input_data = await self.messenger.collect_dynamic_input(
            interaction=interaction, title="Karakter-Skill Kaldır",
            field_names=field_names, field_labels=field_labels,
            field_placeholders=field_placeholders, field_required=field_required
        )
        if not input_data:
            return
        character_identifier = input_data["character_identifier"].strip()
        skill_identifier = input_data["skill_identifier"].strip()
        character_id = None
        try:
            character_id = int(character_identifier)
        except ValueError:
            char = self.character_controller.get_character_by_name(character_identifier)
            if char:
                character_id = char.id
        if not character_id or not self.character_controller.get_character_by_id(character_id):
            await interaction.followup.send(
                f"❌ '{character_identifier}' isimli veya ID'li bir karakter bulunamadı.",
                ephemeral=True
            )
            return
        skill_id = None
        try:
            skill_id = int(skill_identifier)
        except ValueError:
            skill_id = self.skill_controller.get_skill_id_by_name(skill_identifier)
        if not skill_id or not self.skill_controller.get_skill_by_id(skill_id):
            await interaction.followup.send(
                f"❌ '{skill_identifier}' isimli veya ID'li bir skill bulunamadı.",
                ephemeral=True
            )
            return
        success = self.character_controller.remove_skill_from_character(character_id, skill_id)
        if success:
            await interaction.followup.send(
                f"✅ Karakter (ID: {character_id}) – skill (ID: {skill_id}) character_skills tablosundan kaldırıldı.",
                ephemeral=True
            )
        else:
            await interaction.followup.send(
                "❌ Bu (karakter, skill) eşleşmesi tabloda bulunamadı veya kaldırılırken hata oluştu.",
                ephemeral=True
            )
    
    async def add_class_skill(self, interaction: discord.Interaction):
        """
        Add a row to class_skills: class + skill + optional blocked_skill (Admin only).
        All params as name or ID; resolved to ID and verified to exist.
        Returns: None (async function)
        """
        field_names = ["class_identifier", "skill_identifier", "blocked_skill_identifier"]
        field_labels = ["Sınıf İsmi veya ID", "Skill İsmi veya ID", "Blocked Skill İsmi veya ID (opsiyonel)"]
        field_placeholders = ["Örn: Büyücü veya 1", "Örn: Ateş Topu veya 1", "Boş bırakılabilir"]
        field_required = [True, True, False]
        
        input_data = await self.messenger.collect_dynamic_input(
            interaction=interaction,
            title="Class-Skill Ekle",
            field_names=field_names,
            field_labels=field_labels,
            field_placeholders=field_placeholders,
            field_required=field_required
        )
        
        if not input_data:
            return
        
        class_identifier = input_data["class_identifier"].strip()
        skill_identifier = input_data["skill_identifier"].strip()
        blocked_identifier = input_data.get("blocked_skill_identifier", "").strip()
        blocked_skill = None
        
        class_id = None
        try:
            class_id = int(class_identifier)
        except ValueError:
            class_id = self.class_controller.get_class_id_by_name(class_identifier)
        if not class_id:
            await interaction.followup.send(
                f"❌ '{class_identifier}' isimli veya ID'li bir sınıf bulunamadı.",
                ephemeral=True
            )
            return
        class_obj = self.class_controller.get_class_by_id(class_id)
        if not class_obj:
            await interaction.followup.send(
                f"❌ Verilen sınıf (ID: {class_id}) class tablosunda bulunamadı.",
                ephemeral=True
            )
            return
        
        skill_id = None
        try:
            skill_id = int(skill_identifier)
        except ValueError:
            skill_id = self.skill_controller.get_skill_id_by_name(skill_identifier)
        if not skill_id:
            await interaction.followup.send(
                f"❌ '{skill_identifier}' isimli veya ID'li bir skill bulunamadı.",
                ephemeral=True
            )
            return
        skill = self.skill_controller.get_skill_by_id(skill_id)
        if not skill:
            await interaction.followup.send(
                f"❌ Verilen skill (ID: {skill_id}) skill tablosunda bulunamadı.",
                ephemeral=True
            )
            return
        
        blocked_skill_id = None
        if blocked_identifier:
            try:
                blocked_skill_id = int(blocked_identifier)
            except ValueError:
                blocked_skill_id = self.skill_controller.get_skill_id_by_name(blocked_identifier)
            if not blocked_skill_id:
                await interaction.followup.send(
                    f"❌ '{blocked_identifier}' isimli veya ID'li bir blocked skill bulunamadı.",
                    ephemeral=True
                )
                return
            blocked_skill = self.skill_controller.get_skill_by_id(blocked_skill_id)
            if not blocked_skill:
                await interaction.followup.send(
                    f"❌ Verilen blocked skill (ID: {blocked_skill_id}) skill tablosunda bulunamadı.",
                    ephemeral=True
                )
                return
        
        try:
            self.db.execute(
                "INSERT INTO class_skills (class_id, skill_id, blocked_skill_id) VALUES (?, ?, ?)",
                (class_id, skill_id, blocked_skill_id)
            )
            blocked_str = f", blocked: **{blocked_skill.name}**" if blocked_skill else ""
            await interaction.followup.send(
                f"✅ Sınıf **{class_obj.name}** (ID: {class_id}) – skill **{skill.name}** (ID: {skill_id}){blocked_str} class_skills tablosuna eklendi.",
                ephemeral=True
            )
        except sqlite3.IntegrityError:
            await interaction.followup.send(
                "❌ Bu (sınıf, skill) eşleşmesi zaten tabloda mevcut.",
                ephemeral=True
            )
        except Exception as e:
            await interaction.followup.send(
                f"❌ Class-skill eklenirken hata: {str(e)}",
                ephemeral=True
            )
    
    async def remove_race_skill(self, interaction: discord.Interaction):
        """
        Remove a skill from a race (Admin only)
        Collects: race_identifier, skill_identifier
        Returns: None (async function)
        """
        field_names = ["race_identifier", "skill_identifier"]
        field_labels = ["Irk İsmi veya ID", "Skill İsmi veya ID"]
        field_placeholders = ["Örn: İnsan veya 1", "Örn: Ateş Topu veya 1"]
        field_required = [True, True]
        
        input_data = await self.messenger.collect_dynamic_input(
            interaction=interaction,
            title="Irktan Yetenek Kaldır",
            field_names=field_names,
            field_labels=field_labels,
            field_placeholders=field_placeholders,
            field_required=field_required
        )
        
        if not input_data:
            return
        
        # Find race ID
        race_identifier = input_data["race_identifier"].strip()
        race_id = None
        try:
            race_id = int(race_identifier)
        except ValueError:
            race_id = self.race_controller.get_race_id_by_name(race_identifier)
        
        if not race_id:
            await interaction.followup.send(
                f"❌ '{race_identifier}' isimli veya ID'li bir ırk bulunamadı.",
                ephemeral=True
            )
            return
        
        skill_identifier = input_data["skill_identifier"].strip()
        skill_id = None
        try:
            skill_id = int(skill_identifier)
        except ValueError:
            skill_id = self.skill_controller.get_skill_id_by_name(skill_identifier)
        
        if not skill_id:
            await interaction.followup.send(
                f"❌ '{skill_identifier}' isimli veya ID'li bir skill bulunamadı.",
                ephemeral=True
            )
            return
        
        try:
            success = self.race_controller.remove_skill_from_race(race_id, skill_id)
            if success:
                await interaction.followup.send(
                    f"✅ Irk (ID: {race_id})'den skill (ID: {skill_id}) başarıyla kaldırıldı!",
                    ephemeral=True
                )
            else:
                await interaction.followup.send(
                    "❌ Irktan skill kaldırılırken bir hata oluştu.",
                    ephemeral=True
                )
        except Exception as e:
            await interaction.followup.send(
                f"❌ Irktan skill kaldırılırken hata: {str(e)}",
                ephemeral=True
            )
    
    async def test_database(self, interaction: discord.Interaction):
        """
        Test database existence and tables (Temporary function for debugging)
        Returns: None (async function)
        """
        import os
        from pathlib import Path
        from config import DATABASE_PATH
        
        results = []
        
        # Test 1: Database file exists
        db_file_exists = os.path.exists(DATABASE_PATH)
        results.append(f"📁 Veritabanı dosyası: {'✅ Var' if db_file_exists else '❌ Yok'} ({DATABASE_PATH})")
        
        if not db_file_exists:
            await interaction.response.send_message(
                f"```\n" + "\n".join(results) + "\n```",
                ephemeral=True
            )
            return
        
        # Test 2: Database connection
        try:
            self.db.connect()
            results.append("🔌 Veritabanı bağlantısı: ✅ Başarılı")
        except Exception as e:
            results.append(f"🔌 Veritabanı bağlantısı: ❌ Hata - {str(e)}")
            await interaction.response.send_message(
                f"```\n" + "\n".join(results) + "\n```",
                ephemeral=True
            )
            return
        
        # Test 3: Check if items table exists
        try:
            query = "SELECT name FROM sqlite_master WHERE type='table' AND name='items'"
            row = self.db.fetch_one(query)
            items_table_exists = row is not None
            results.append(f"📊 'items' tablosu: {'✅ Var' if items_table_exists else '❌ Yok'}")
        except Exception as e:
            results.append(f"📊 'items' tablosu kontrolü: ❌ Hata - {str(e)}")
            items_table_exists = False
        
        # Test 4: Check all tables
        try:
            query = "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
            rows = self.db.fetch_all(query)
            table_names = [row["name"] for row in rows]
            results.append(f"📋 Tüm tablolar ({len(table_names)} adet): {', '.join(table_names) if table_names else 'Hiç tablo yok'}")
        except Exception as e:
            results.append(f"📋 Tablo listesi: ❌ Hata - {str(e)}")
        
        # Test 5: Check items count
        if items_table_exists:
            try:
                query = "SELECT COUNT(*) as count FROM items"
                row = self.db.fetch_one(query)
                item_count = row["count"] if row else 0
                results.append(f"🔢 'items' tablosundaki kayıt sayısı: {item_count}")
                
                # Test 6: Get first few items
                if item_count > 0:
                    query = "SELECT id, name FROM items LIMIT 5"
                    rows = self.db.fetch_all(query)
                    items_list = [f"ID:{r['id']} - {r['name']}" for r in rows]
                    results.append(f"📝 İlk 5 item: {', '.join(items_list)}")
            except Exception as e:
                results.append(f"🔢 Item sayısı kontrolü: ❌ Hata - {str(e)}")
        
        # Send results
        result_text = "\n".join(results)
        await interaction.response.send_message(
            f"```\n{result_text}\n```",
            ephemeral=True
        )
    
    async def show_item(self, interaction: discord.Interaction):
        """
        Show item details by name or ID (Admin only)
        Returns: None (async function)
        """
        field_names = ["item_identifier"]
        field_labels = ["Item İsmi veya ID"]
        field_placeholders = ["Örn: Kılıç veya 1"]
        field_required = [True]
        
        input_data = await self.messenger.collect_dynamic_input(
            interaction=interaction,
            title="Item Detayları",
            field_names=field_names,
            field_labels=field_labels,
            field_placeholders=field_placeholders,
            field_required=field_required
        )
        
        if not input_data:
            return
        
        identifier = input_data["item_identifier"].strip()
        
        # Find item ID
        item_id = None
        try:
            item_id = int(identifier)
        except ValueError:
            item_id = self.item_controller.get_item_id_by_name(identifier)
        
        if not item_id:
            await interaction.followup.send(
                f"❌ '{identifier}' isimli veya ID'li bir item bulunamadı.",
                ephemeral=True
            )
            return
        
        # Get item details
        try:
            item = self.item_controller.get_item_by_id(item_id)
            if not item:
                await interaction.followup.send(
                    f"❌ Item (ID: {item_id}) bulunamadı.",
                    ephemeral=True
                )
                return
            
            # Get skill names linked via item_skills
            skill_rows = self.db.fetch_all("SELECT skill_id FROM item_skills WHERE item_id = ?", (item_id,))
            skill_names = []
            for row in skill_rows:
                sid = row["skill_id"]
                skill = self.skill_controller.get_skill_by_id(sid)
                if skill:
                    skill_names.append(skill.name)
            skills_value = ", ".join(skill_names) if skill_names else "Yok"
            
            # Create embed with item details
            embed = self.messenger.create_embed(
                title=f"📦 {item.name}",
                description=item.description if item.description else "*Açıklama yok*",
                color=0x3498db,
                fields=[
                    {"name": "🆔 ID", "value": str(item.id), "inline": True},
                    {"name": "📝 İsim", "value": item.name, "inline": True},
                    {"name": "📄 Açıklama", "value": item.description if item.description else "*Açıklama yok*", "inline": False},
                    {"name": "🎯 Bağlı Skilller", "value": skills_value, "inline": False}
                ],
                footer=f"Item ID: {item.id}"
            )
            await interaction.followup.send(embed=embed, ephemeral=True)
        except Exception as e:
            await interaction.followup.send(
                f"❌ Item detayları alınırken hata: {str(e)}",
                ephemeral=True
            )
    
    async def list_items(self, interaction: discord.Interaction):
        """
        List all items (Admin only)
        Returns: None (async function)
        """
        try:
            items = self.item_controller.get_all_items()
            if not items:
                await interaction.response.send_message(
                    "📋 Henüz hiç item bulunmuyor.",
                    ephemeral=True
                )
                return
            
            # Create embed with item list
            items_text = "\n".join([f"**ID:** {item['id']} - **İsim:** {item['name']}" for item in items])
            embed = self.messenger.create_embed(
                title="📋 Tüm Itemler",
                description=items_text[:2000] if len(items_text) > 2000 else items_text,
                color=0x3498db
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
        except Exception as e:
            await interaction.response.send_message(
                f"❌ Itemler listelenirken hata: {str(e)}",
                ephemeral=True
            )
    
    async def list_races(self, interaction: discord.Interaction):
        """
        List all races (Admin only)
        Returns: None (async function)
        """
        try:
            races = self.race_controller.get_all_races()
            if not races:
                await interaction.response.send_message(
                    "📋 Henüz hiç ırk bulunmuyor.",
                    ephemeral=True
                )
                return
            
            # Create embed with race list
            races_text = "\n".join([f"**ID:** {race['id']} - **İsim:** {race['name']}" for race in races])
            embed = self.messenger.create_embed(
                title="📋 Tüm Irklar",
                description=races_text[:2000] if len(races_text) > 2000 else races_text,
                color=0x3498db
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
        except Exception as e:
            await interaction.response.send_message(
                f"❌ Irklar listelenirken hata: {str(e)}",
                ephemeral=True
            )
    
    async def list_classes(self, interaction: discord.Interaction):
        """
        List all classes (Admin only)
        Returns: None (async function)
        """
        try:
            classes = self.class_controller.get_all_classes()
            if not classes:
                await interaction.response.send_message(
                    "📋 Henüz hiç sınıf bulunmuyor.",
                    ephemeral=True
                )
                return
            
            # Create embed with class list
            classes_text = "\n".join([f"**ID:** {cls['id']} - **İsim:** {cls['name']}" for cls in classes])
            embed = self.messenger.create_embed(
                title="📋 Tüm Sınıflar",
                description=classes_text[:2000] if len(classes_text) > 2000 else classes_text,
                color=0x3498db
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
        except Exception as e:
            await interaction.response.send_message(
                f"❌ Sınıflar listelenirken hata: {str(e)}",
                ephemeral=True
            )
    
    async def list_skills(self, interaction: discord.Interaction):
        """
        List all skills (Admin only)
        Returns: None (async function)
        """
        try:
            skills = self.skill_controller.get_all_skills()
            if not skills:
                await interaction.response.send_message(
                    "📋 Henüz hiç skill bulunmuyor.",
                    ephemeral=True
                )
                return
            
            # Create embed with skill list
            skills_text = "\n".join([f"**ID:** {skill['id']} - **İsim:** {skill['name']}" for skill in skills])
            embed = self.messenger.create_embed(
                title="📋 Tüm Skilller",
                description=skills_text[:2000] if len(skills_text) > 2000 else skills_text,
                color=0x3498db
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
        except Exception as e:
            await interaction.response.send_message(
                f"❌ Skilller listelenirken hata: {str(e)}",
                ephemeral=True
            )
    
    async def list_zanaatlar(self, interaction: discord.Interaction):
        """
        List all zanaatlar (Admin only)
        Returns: None (async function)
        """
        try:
            zanaatlar = self.zanaat_controller.get_all_zanaatlar()
            if not zanaatlar:
                await interaction.response.send_message(
                    "📋 Henüz hiç zanaat bulunmuyor.",
                    ephemeral=True
                )
                return
            
            # Create embed with zanaat list
            zanaat_text = "\n".join([f"**ID:** {z['id']} - **İsim:** {z['name']}" for z in zanaatlar])
            embed = self.messenger.create_embed(
                title="📋 Tüm Zanaatlar",
                description=zanaat_text[:2000] if len(zanaat_text) > 2000 else zanaat_text,
                color=0x3498db
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
        except Exception as e:
            await interaction.response.send_message(
                f"❌ Zanaatlar listelenirken hata: {str(e)}",
                ephemeral=True
            )
    
    async def list_characters(self, interaction: discord.Interaction):
        """
        List all characters (Admin only)
        Returns: None (async function)
        """
        await interaction.response.defer(ephemeral=True)
        try:
            characters = self.character_controller.get_all_characters()
            if not characters:
                await interaction.followup.send(
                    "📋 Henüz hiç karakter bulunmuyor.",
                    ephemeral=True
                )
                return
            
            # Create embed with character list (sorted by total_xp descending)
            chars_text = "\n".join([f"**ID:** {char['id']} - **İsim:** {char['name']} - **XP:** {char.get('total_xp', 0)}" for char in characters])
            embed = self.messenger.create_embed(
                title="📋 Tüm Karakterler (XP'ye göre sıralı)",
                description=chars_text[:2000] if len(chars_text) > 2000 else chars_text,
                color=0x3498db
            )
            await interaction.followup.send(embed=embed, ephemeral=True)
        except Exception as e:
            await interaction.followup.send(
                f"❌ Karakterler listelenirken hata: {str(e)}",
                ephemeral=True
            )
    
    async def list_users(self, interaction: discord.Interaction):
        """
        List all users (Admin only)
        Returns: None (async function)
        """
        try:
            users = self.user_controller.get_all_users()
            if not users:
                await interaction.response.send_message(
                    "📋 Henüz hiç kullanıcı bulunmuyor.",
                    ephemeral=True
                )
                return
            
            # Create embed with user list
            users_text = "\n".join([f"**ID:** {user['id']} - **Discord ID:** {user['discord_id']} - **Character ID:** {user['character_id'] or 'Yok'}" for user in users])
            embed = self.messenger.create_embed(
                title="📋 Tüm Kullanıcılar",
                description=users_text[:2000] if len(users_text) > 2000 else users_text,
                color=0x3498db
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
        except Exception as e:
            await interaction.response.send_message(
                f"❌ Kullanıcılar listelenirken hata: {str(e)}",
                ephemeral=True
            )
    
    async def show_race(self, interaction: discord.Interaction):
        """
        Show race details by name or ID (Admin only)
        Returns: None (async function)
        """
        field_names = ["race_identifier"]
        field_labels = ["Irk İsmi veya ID"]
        field_placeholders = ["Örn: İnsan veya 1"]
        field_required = [True]
        
        input_data = await self.messenger.collect_dynamic_input(
            interaction=interaction,
            title="Irk Detayları",
            field_names=field_names,
            field_labels=field_labels,
            field_placeholders=field_placeholders,
            field_required=field_required
        )
        
        if not input_data:
            return
        
        identifier = input_data["race_identifier"].strip()
        
        # Find race ID
        race_id = None
        try:
            race_id = int(identifier)
        except ValueError:
            race_id = self.race_controller.get_race_id_by_name(identifier)
        
        if not race_id:
            await interaction.followup.send(
                f"❌ '{identifier}' isimli veya ID'li bir ırk bulunamadı.",
                ephemeral=True
            )
            return
        
        # Get race details
        try:
            race = self.race_controller.get_race_by_id(race_id)
            if not race:
                await interaction.followup.send(
                    f"❌ Irk (ID: {race_id}) bulunamadı.",
                    ephemeral=True
                )
                return
            
            # Irka bağlı skill'leri race_skills tablosundan al (ID + isim listesi)
            skill_rows = self.db.fetch_all(
                "SELECT skill_id, blocked_skill_id FROM race_skills WHERE race_id = ?",
                (race_id,)
            )
            skill_lines = []
            for row in skill_rows:
                sid = row["skill_id"]
                skill_obj = self.skill_controller.get_skill_by_id(sid)
                if skill_obj:
                    blocked_id = row["blocked_skill_id"]
                    line = f"**ID:** {sid} – **İsim:** {skill_obj.name}"
                    if blocked_id:
                        blocked = self.skill_controller.get_skill_by_id(blocked_id)
                        line += f" (blocked: ID {blocked_id}" + (f" – {blocked.name}" if blocked else "") + ")"
                    skill_lines.append(line)
            skills_value = "\n".join(skill_lines) if skill_lines else "Yok"
            
            # Create embed with race details
            fields = [
                {"name": "🆔 ID", "value": str(race.id), "inline": True},
                {"name": "📝 İsim", "value": race.name, "inline": True},
                {"name": "📄 Açıklama", "value": race.description if race.description else "*Açıklama yok*", "inline": False},
                {"name": "🎯 Bağlı Skilller", "value": skills_value, "inline": False},
                {"name": "💪 Temel Güç", "value": str(race.base_güc), "inline": True},
                {"name": "⚡ Temel Hız", "value": str(race.base_hız), "inline": True},
                {"name": "🛡️ Temel Dayanıklılık", "value": str(race.base_dayanıklılık), "inline": True},
                {"name": "🔮 Temel Mana Deposu", "value": str(race.base_mana_deposu), "inline": True},
                {"name": "🧠 Temel Zeka", "value": str(race.base_zeka), "inline": True},
                {"name": "✨ Temel Büyü Gücü", "value": str(race.base_büyü_gücü), "inline": True},
                {"name": "🍀 Temel Şans", "value": str(race.base_şans), "inline": True}
            ]
            embed = self.messenger.create_embed(
                title=f"🏛️ {race.name}",
                description=race.description if race.description else "*Açıklama yok*",
                color=0x3498db,
                fields=fields,
                footer=f"Irk ID: {race.id}"
            )
            await interaction.followup.send(embed=embed, ephemeral=True)
        except Exception as e:
            await interaction.followup.send(
                f"❌ Irk detayları alınırken hata: {str(e)}",
                ephemeral=True
            )
    
    async def show_class(self, interaction: discord.Interaction):
        """
        Show class details by name or ID (Admin only)
        Returns: None (async function)
        """
        field_names = ["class_identifier"]
        field_labels = ["Sınıf İsmi veya ID"]
        field_placeholders = ["Örn: Büyücü veya 1"]
        field_required = [True]
        
        input_data = await self.messenger.collect_dynamic_input(
            interaction=interaction,
            title="Sınıf Detayları",
            field_names=field_names,
            field_labels=field_labels,
            field_placeholders=field_placeholders,
            field_required=field_required
        )
        
        if not input_data:
            return
        
        identifier = input_data["class_identifier"].strip()
        
        # Find class ID
        class_id = None
        try:
            class_id = int(identifier)
        except ValueError:
            class_id = self.class_controller.get_class_id_by_name(identifier)
        
        if not class_id:
            await interaction.followup.send(
                f"❌ '{identifier}' isimli veya ID'li bir sınıf bulunamadı.",
                ephemeral=True
            )
            return
        
        # Get class details
        try:
            class_obj = self.class_controller.get_class_by_id(class_id)
            if not class_obj:
                await interaction.followup.send(
                    f"❌ Sınıf (ID: {class_id}) bulunamadı.",
                    ephemeral=True
                )
                return
            
            # Sınıfa bağlı skill'leri class_skills tablosundan al (ID + isim listesi)
            skill_rows = self.db.fetch_all(
                "SELECT skill_id, blocked_skill_id FROM class_skills WHERE class_id = ?",
                (class_id,)
            )
            skill_lines = []
            for row in skill_rows:
                sid = row["skill_id"]
                skill = self.skill_controller.get_skill_by_id(sid)
                if skill:
                    blocked_id = row["blocked_skill_id"]
                    line = f"**ID:** {sid} – **İsim:** {skill.name}"
                    if blocked_id:
                        blocked = self.skill_controller.get_skill_by_id(blocked_id)
                        line += f" (blocked: ID {blocked_id}" + (f" – {blocked.name}" if blocked else "") + ")"
                    skill_lines.append(line)
            skills_value = "\n".join(skill_lines) if skill_lines else "Yok"
            
            # Create embed with class details
            embed = self.messenger.create_embed(
                title=f"⚔️ {class_obj.name}",
                description=class_obj.description if class_obj.description else "*Açıklama yok*",
                color=0x3498db,
                fields=[
                    {"name": "🆔 ID", "value": str(class_obj.id), "inline": True},
                    {"name": "📝 İsim", "value": class_obj.name, "inline": True},
                    {"name": "📄 Açıklama", "value": class_obj.description if class_obj.description else "*Açıklama yok*", "inline": False},
                    {"name": "🎯 Bağlı Skilller", "value": skills_value, "inline": False}
                ],
                footer=f"Sınıf ID: {class_obj.id}"
            )
            await interaction.followup.send(embed=embed, ephemeral=True)
        except Exception as e:
            await interaction.followup.send(
                f"❌ Sınıf detayları alınırken hata: {str(e)}",
                ephemeral=True
            )
    
    async def show_skill(self, interaction: discord.Interaction):
        """
        Show skill details by name or ID (Admin only)
        Returns: None (async function)
        """
        field_names = ["skill_identifier"]
        field_labels = ["Skill İsmi veya ID"]
        field_placeholders = ["Örn: Ateş Topu veya 1"]
        field_required = [True]
        
        input_data = await self.messenger.collect_dynamic_input(
            interaction=interaction,
            title="Skill Detayları",
            field_names=field_names,
            field_labels=field_labels,
            field_placeholders=field_placeholders,
            field_required=field_required
        )
        
        if not input_data:
            return
        
        identifier = input_data["skill_identifier"].strip()
        
        # Find skill ID
        skill_id = None
        try:
            skill_id = int(identifier)
        except ValueError:
            skill_id = self.skill_controller.get_skill_id_by_name(identifier)
        
        if not skill_id:
            await interaction.followup.send(
                f"❌ '{identifier}' isimli veya ID'li bir skill bulunamadı.",
                ephemeral=True
            )
            return
        
        # Get skill details
        try:
            skill = self.skill_controller.get_skill_by_id(skill_id)
            if not skill:
                await interaction.followup.send(
                    f"❌ Skill (ID: {skill_id}) bulunamadı.",
                    ephemeral=True
                )
                return
            
            # Create embed with skill details
            fields = [
                {"name": "🆔 ID", "value": str(skill.id), "inline": True},
                {"name": "📝 İsim", "value": skill.name, "inline": True},
                {"name": "📄 Açıklama", "value": skill.description if skill.description else "*Açıklama yok*", "inline": False},
                {"name": "📊 Min Versiyon", "value": skill.min_version if skill.min_version else "*Belirtilmemiş*", "inline": True},
                {"name": "📊 Max Versiyon", "value": skill.max_version if skill.max_version else "*Belirtilmemiş*", "inline": True},
                {"name": "⭐ XP", "value": str(skill.xp), "inline": True}
            ]
            embed = self.messenger.create_embed(
                title=f"🎯 {skill.name}",
                description=skill.description if skill.description else "*Açıklama yok*",
                color=0x3498db,
                fields=fields,
                footer=f"Skill ID: {skill.id}"
            )
            await interaction.followup.send(embed=embed, ephemeral=True)
        except Exception as e:
            await interaction.followup.send(
                f"❌ Skill detayları alınırken hata: {str(e)}",
                ephemeral=True
            )
    
    async def show_zanaat(self, interaction: discord.Interaction):
        """
        Show zanaat details by name or ID (Admin only)
        Returns: None (async function)
        """
        field_names = ["zanaat_identifier"]
        field_labels = ["Zanaat İsmi veya ID"]
        field_placeholders = ["Örn: Klan Lideri veya 1"]
        field_required = [True]
        
        input_data = await self.messenger.collect_dynamic_input(
            interaction=interaction,
            title="Zanaat Detayları",
            field_names=field_names,
            field_labels=field_labels,
            field_placeholders=field_placeholders,
            field_required=field_required
        )
        
        if not input_data:
            return
        
        identifier = input_data["zanaat_identifier"].strip()
        
        # Find zanaat ID
        zanaat_id = None
        try:
            zanaat_id = int(identifier)
        except ValueError:
            zanaat_id = self.zanaat_controller.get_zanaat_id_by_name(identifier)
        
        if not zanaat_id:
            await interaction.followup.send(
                f"❌ '{identifier}' isimli veya ID'li bir zanaat bulunamadı.",
                ephemeral=True
            )
            return
        
        # Get zanaat details
        try:
            zanaat = self.zanaat_controller.get_zanaat_by_id(zanaat_id)
            if not zanaat:
                await interaction.followup.send(
                    f"❌ Zanaat (ID: {zanaat_id}) bulunamadı.",
                    ephemeral=True
                )
                return
            
            # Create embed with zanaat details
            embed = self.messenger.create_embed(
                title=f"🔧 {zanaat.name}",
                description="Zanaat bilgileri",
                color=0x3498db,
                fields=[
                    {"name": "🆔 ID", "value": str(zanaat.id), "inline": True},
                    {"name": "📝 İsim", "value": zanaat.name, "inline": True}
                ],
                footer=f"Zanaat ID: {zanaat.id}"
            )
            await interaction.followup.send(embed=embed, ephemeral=True)
        except Exception as e:
            await interaction.followup.send(
                f"❌ Zanaat detayları alınırken hata: {str(e)}",
                ephemeral=True
            )
    
    async def show_character(self, interaction: discord.Interaction):
        """
        Show character details by name or ID (Admin only)
        Returns: None (async function)
        """
        field_names = ["character_identifier"]
        field_labels = ["Karakter İsmi veya ID"]
        field_placeholders = ["Örn: Aragorn veya 1"]
        field_required = [True]
        
        input_data = await self.messenger.collect_dynamic_input(
            interaction=interaction,
            title="Karakter Detayları",
            field_names=field_names,
            field_labels=field_labels,
            field_placeholders=field_placeholders,
            field_required=field_required
        )
        
        if not input_data:
            return
        
        identifier = input_data["character_identifier"].strip()
        
        # Find character ID (by name or ID)
        character_id = None
        try:
            character_id = int(identifier)
        except ValueError:
            character_by_name = self.character_controller.get_character_by_name(identifier)
            if character_by_name:
                character_id = character_by_name.id
        
        if not character_id:
            await interaction.followup.send(
                f"❌ '{identifier}' isimli veya ID'li bir karakter bulunamadı.",
                ephemeral=True
            )
            return
        
        # Get character details
        try:
            character = self.character_controller.get_character_by_id(character_id)
            if not character:
                await interaction.followup.send(
                    f"❌ Karakter (ID: {character_id}) bulunamadı.",
                    ephemeral=True
                )
                return
            
            # Get race name if race_id exists
            race_name = "Bilinmiyor"
            if character.race_id:
                race = self.race_controller.get_race_by_id(character.race_id)
                if race:
                    race_name = race.name
            
            # Get zanaat name if zanaat_id exists
            zanaat_name = "Yok"
            if character.zanaat_id:
                zanaat = self.zanaat_controller.get_zanaat_by_id(character.zanaat_id)
                if zanaat:
                    zanaat_name = zanaat.name
            
            # Get class name if class_id exists
            class_name = "Yok"
            if getattr(character, "class_id", None):
                class_obj = self.class_controller.get_class_by_id(character.class_id)
                if class_obj:
                    class_name = class_obj.name
            
            # Bağlı Skilller from character_skills
            skill_rows = self.db.fetch_all("SELECT skill_id FROM character_skills WHERE character_id = ?", (character.id,))
            skill_lines = []
            for row in skill_rows:
                sid = row["skill_id"]
                skill_obj = self.skill_controller.get_skill_by_id(sid)
                if skill_obj:
                    skill_lines.append(f"**ID:** {sid} – **İsim:** {skill_obj.name}")
            skills_value = "\n".join(skill_lines) if skill_lines else "Yok"
            
            current_xp = getattr(character, "current_xp", 0)
            total_xp = getattr(character, "total_xp", 0)
            
            # Create embed with character details
            fields = [
                {"name": "🆔 ID", "value": str(character.id), "inline": True},
                {"name": "📝 İsim", "value": character.name, "inline": True},
                {"name": "🏛️ Irk", "value": race_name, "inline": True},
                {"name": "⚔️ Sınıf", "value": class_name, "inline": True},
                {"name": "🔧 Zanaat", "value": zanaat_name, "inline": True},
                {"name": "📄 Açıklama", "value": character.character_description if character.character_description else "*Açıklama yok*", "inline": False},
                {"name": "🎯 Bağlı Skilller", "value": skills_value, "inline": False},
                {"name": "📊 Current XP", "value": str(current_xp), "inline": True},
                {"name": "📊 Total XP", "value": str(total_xp), "inline": True},
                {"name": "💪 Güç", "value": str(character.güc), "inline": True},
                {"name": "⚡ Hız", "value": str(character.hız), "inline": True},
                {"name": "🛡️ Dayanıklılık", "value": str(character.dayanıklılık), "inline": True},
                {"name": "🔮 Mana Deposu", "value": str(character.mana_deposu), "inline": True},
                {"name": "🧠 Zeka", "value": str(character.zeka), "inline": True},
                {"name": "✨ Büyü Gücü", "value": str(character.büyü_gücü), "inline": True},
                {"name": "🍀 Şans", "value": str(character.şans), "inline": True}
            ]
            embed = self.messenger.create_embed(
                title=f"👤 {character.name}",
                description=character.character_description if character.character_description else "*Açıklama yok*",
                color=0x3498db,
                fields=fields,
                footer=f"Karakter ID: {character.id}"
            )
            await interaction.followup.send(embed=embed, ephemeral=True)
        except Exception as e:
            await interaction.followup.send(
                f"❌ Karakter detayları alınırken hata: {str(e)}",
                ephemeral=True
            )
    
    async def show_user(self, interaction: discord.Interaction):
        """
        Show user details by ID (Admin only)
        Returns: None (async function)
        """
        field_names = ["user_identifier"]
        field_labels = ["Kullanıcı ID"]
        field_placeholders = ["Örn: 1"]
        field_required = [True]
        
        input_data = await self.messenger.collect_dynamic_input(
            interaction=interaction,
            title="Kullanıcı Detayları",
            field_names=field_names,
            field_labels=field_labels,
            field_placeholders=field_placeholders,
            field_required=field_required
        )
        
        if not input_data:
            return
        
        identifier = input_data["user_identifier"].strip()
        
        # Find user ID
        user_id = None
        try:
            user_id = int(identifier)
        except ValueError:
            await interaction.followup.send(
                f"❌ Geçerli bir kullanıcı ID'si giriniz.",
                ephemeral=True
            )
            return
        
        # Get user details
        try:
            user = self.user_controller.get_user_by_id(user_id)
            if not user:
                await interaction.followup.send(
                    f"❌ Kullanıcı (ID: {user_id}) bulunamadı.",
                    ephemeral=True
                )
                return
            
            # Get character info if character_id exists
            character_name = "Yok"
            character_current_xp = "—"
            character_total_xp = "—"
            if user.user_character_id:
                character = self.character_controller.get_character_by_id(user.user_character_id)
                if character:
                    character_name = character.name
                    character_current_xp = str(getattr(character, "current_xp", 0))
                    character_total_xp = str(getattr(character, "total_xp", 0))
            
            # Create embed with user details
            embed = self.messenger.create_embed(
                title=f"👤 Kullanıcı #{user.user_id}",
                description="Kullanıcı bilgileri",
                color=0x3498db,
                fields=[
                    {"name": "🆔 Kullanıcı ID", "value": str(user.user_id), "inline": True},
                    {"name": "🆔 Discord ID", "value": user.user_discord_id, "inline": True},
                    {"name": "👤 Karakter", "value": character_name, "inline": True},
                    {"name": "🆔 Karakter ID", "value": str(user.user_character_id) if user.user_character_id else "Yok", "inline": True},
                    {"name": "📊 Karakter Current XP", "value": character_current_xp, "inline": True},
                    {"name": "📊 Karakter Total XP", "value": character_total_xp, "inline": True}
                ],
                footer=f"Kullanıcı ID: {user.user_id}"
            )
            await interaction.followup.send(embed=embed, ephemeral=True)
        except Exception as e:
            await interaction.followup.send(
                f"❌ Kullanıcı detayları alınırken hata: {str(e)}",
                ephemeral=True
            )
    
    async def give_character_reward(self, interaction: discord.Interaction):
        """
        Give XP or stat points to a character (Admin only)
        Uses two-stage flow: first modal = character ID/name, then button opens second modal = reward type + amount.
        Returns: None (async function)
        """
        field_names = ["character_identifier"]
        field_labels = ["Karakter İsmi veya ID"]
        field_placeholders = ["Örn: Aragorn veya 1"]
        field_required = [True]
        
        input_data = await self.messenger.collect_dynamic_input(
            interaction=interaction,
            title="Karakter Ödül Verme",
            field_names=field_names,
            field_labels=field_labels,
            field_placeholders=field_placeholders,
            field_required=field_required
        )
        
        if not input_data:
            return
        
        identifier = input_data["character_identifier"].strip()
        character_id = None
        try:
            character_id = int(identifier)
        except ValueError:
            character = self.character_controller.get_character_by_name(identifier)
            if character:
                character_id = character.id
        
        if not character_id:
            await interaction.followup.send(
                f"❌ '{identifier}' isimli veya ID'li bir karakter bulunamadı.",
                ephemeral=True
            )
            return
        
        character = self.character_controller.get_character_by_id(character_id)
        if not character:
            await interaction.followup.send(
                f"❌ Karakter (ID: {character_id}) bulunamadı.",
                ephemeral=True
            )
            return
        
        valid_types = ['xp', 'güc', 'hız', 'dayanıklılık', 'mana_deposu', 'zeka', 'büyü_gücü', 'şans']
        admin_system_ref = self

        class RewardModal(discord.ui.Modal, title=f"{character.name} - Ödül / Geri Al"):
            reward_type_input = discord.ui.TextInput(
                label="Ödül türü",
                placeholder="xp, güc, hız, dayanıklılık, mana_deposu, zeka, büyü_gücü, şans",
                required=True,
                max_length=32
            )
            amount_input = discord.ui.TextInput(
                label="Miktar (pozitif: ekle, negatif: geri al)",
                placeholder="Örn: 100 veya -50",
                required=True,
                max_length=16
            )

            async def on_submit(self, modal_interaction: discord.Interaction):
                reward_type = self.reward_type_input.value.strip().lower()
                try:
                    amount = int(self.amount_input.value.strip())
                except ValueError:
                    await modal_interaction.response.send_message(
                        "❌ Miktar geçerli bir tam sayı olmalıdır (pozitif veya negatif).",
                        ephemeral=True
                    )
                    return
                if reward_type not in valid_types:
                    await modal_interaction.response.send_message(
                        f"❌ Geçersiz ödül türü. Geçerli: {', '.join(valid_types)}",
                        ephemeral=True
                    )
                    return
                try:
                    if reward_type == 'xp':
                        success = admin_system_ref.character_controller.update_character_xp(character_id, amount)
                        stat_display = "XP"
                    else:
                        success = admin_system_ref.character_controller.update_character_stat(character_id, reward_type, amount)
                        stat_display = reward_type.capitalize()
                    if not success:
                        await modal_interaction.response.send_message(
                            "❌ Karakter güncellenirken bir hata oluştu.",
                            ephemeral=True
                        )
                        return
                    updated_character = admin_system_ref.character_controller.get_character_by_id(character_id)
                    if reward_type == 'xp':
                        new_value_str = f"Current XP: {getattr(updated_character, 'current_xp', 0)}, Total XP: {getattr(updated_character, 'total_xp', 0)}"
                    else:
                        new_value_str = str(getattr(updated_character, reward_type, 'N/A'))
                    if amount >= 0:
                        action_text = f"{amount} {stat_display} eklendi."
                        title = "✅ Ödül Verildi"
                        color = 0x00ff00
                    else:
                        action_text = f"{abs(amount)} {stat_display} geri alındı."
                        title = "✅ Değer Düşürüldü"
                        color = 0xf39c12
                    embed = admin_system_ref.messenger.create_embed(
                        title=title,
                        description=f"{character.name} karakterine {action_text}",
                        color=color,
                        fields=[
                            {"name": "📝 Karakter", "value": updated_character.name, "inline": True},
                            {"name": "🆔 ID", "value": str(updated_character.id), "inline": True},
                            {"name": "📊 Yeni Değer", "value": new_value_str, "inline": True}
                        ]
                    )
                    await modal_interaction.response.send_message(embed=embed, ephemeral=True)
                except Exception as e:
                    await modal_interaction.response.send_message(
                        f"❌ Ödül verilirken hata: {str(e)}",
                        ephemeral=True
                    )

        class RewardButton(discord.ui.View):
            def __init__(self, *, timeout=300):
                super().__init__(timeout=timeout)

            @discord.ui.button(label="Ödül türü ve miktar gir", style=discord.ButtonStyle.primary)
            async def submit_reward(self, btn_interaction: discord.Interaction, button: discord.ui.Button):
                if btn_interaction.user != interaction.user:
                    await btn_interaction.response.send_message("Bu butonu sadece komutu kullanan kişi kullanabilir.", ephemeral=True)
                    return
                await btn_interaction.response.send_modal(RewardModal())

        await interaction.followup.send(
            f"✅ Karakter bulundu: **{character.name}** (ID: {character_id}). Aşağıdaki butona tıklayıp ödül türü ve miktarı girin (pozitif: ekle, negatif: geri al).",
            view=RewardButton(),
            ephemeral=True
        )

    async def admin_character_inventory(
        self,
        interaction: discord.Interaction,
        action: str,
        character_identifier: str,
        item_identifier: str,
        amount: int = 1
    ):
        """
        Give item to a character or remove item from character's inventory (Admin only).
        action: "give" or "remove". character_identifier and item_identifier: name or ID.
        amount: quantity to add or remove (default 1). Returns: None (async).
        """
        await interaction.response.defer(ephemeral=True)
        raw_char = (character_identifier or "").strip()
        raw_item = (item_identifier or "").strip()
        if not raw_char or not raw_item:
            await interaction.followup.send(
                "❌ Karakter ve eşya ismi/ID girin.",
                ephemeral=True
            )
            return
        if amount < 1:
            await interaction.followup.send(
                "❌ Adet 1 veya daha fazla olmalıdır.",
                ephemeral=True
            )
            return
        character_id = None
        try:
            character_id = int(raw_char)
        except ValueError:
            char = self.character_controller.get_character_by_name(raw_char)
            if char:
                character_id = char.id
        if not character_id:
            await interaction.followup.send(
                f"❌ '{raw_char}' isimli veya ID'li bir karakter bulunamadı.",
                ephemeral=True
            )
            return
        character = self.character_controller.get_character_by_id(character_id)
        if not character:
            await interaction.followup.send(
                f"❌ Karakter (ID: {character_id}) bulunamadı.",
                ephemeral=True
            )
            return
        item_id = None
        try:
            item_id = int(raw_item)
        except ValueError:
            item_id = self.item_controller.get_item_id_by_name(raw_item)
        if not item_id:
            await interaction.followup.send(
                f"❌ '{raw_item}' isimli veya ID'li bir eşya bulunamadı.",
                ephemeral=True
            )
            return
        item = self.item_controller.get_item_by_id(item_id)
        item_name = item.name if item else str(item_id)
        if action == "give":
            self.character_envanter_controller.add_item(character_id, item_id, amount)
            await interaction.followup.send(
                f"✅ **{character.name}** karakterine **{item_name}** x{amount} eklendi.",
                ephemeral=True
            )
        elif action == "remove":
            ok = self.character_envanter_controller.remove_item(character_id, item_id, amount)
            if not ok:
                await interaction.followup.send(
                    f"❌ **{character.name}** envanterinde **{item_name}** yok veya adet yetersiz.",
                    ephemeral=True
                )
                return
            await interaction.followup.send(
                f"✅ **{character.name}** envanterinden **{item_name}** x{amount} silindi.",
                ephemeral=True
            )
        else:
            await interaction.followup.send(
                "❌ Geçersiz işlem. 'give' veya 'remove' kullanın.",
                ephemeral=True
            )