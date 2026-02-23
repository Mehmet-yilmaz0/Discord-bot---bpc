"""
Player System
"""
import discord
from discord.ext import commands
from typing import Optional, Dict
from database import Database
from controller.raceController import RaceController
from controller.zanaatController import ZanaatController
from controller.characterController import CharacterController
from controller.classController import ClassController
from controller.skillcontroller import SkillController
from controller.userController import UserController
from controller.characterEnvanterController import CharacterEnvanterController
from controller.itemController import ItemController
from system.discordSystem import DiscordMessenger

class PlayerSystem:
    """Player system for character registration and management"""
    
    def __init__(self, bot: commands.Bot, db: Database):
        """
        Initialize PlayerSystem with bot and database instances
        """
        self.bot = bot
        self.db = db
        self.messenger = DiscordMessenger(bot)
        self.race_controller = RaceController(db)
        self.zanaat_controller = ZanaatController(db)
        self.character_controller = CharacterController(db)
        self.class_controller = ClassController(db)
        self.skill_controller = SkillController(db)
        self.user_controller = UserController(db)
        self.character_envanter_controller = CharacterEnvanterController(db)
        self.item_controller = ItemController(db)
    
    async def characterRegister(self, interaction: discord.Interaction):
        """
        Character registration command
        Collects character information via dynamic input and registers the character
        Uses two modals due to Discord's 5 field limit
        Returns: None (async function)
        """
        # Respond immediately with modal to avoid "Unknown interaction" (3s Discord limit)
        # Second modal: feature_name, user_name (2 fields)
        class SecondCharacterModal(discord.ui.Modal, title="Karakter Kaydı - 2/2"):
            feature_name = discord.ui.TextInput(
                label="Özellik İsmi",
                placeholder="Örn: Kılıç Ustası",
                required=True,
                max_length=100
            )
            user_name = discord.ui.TextInput(
                label="Kullanıcı İsmi",
                placeholder="Discord adı, sunucu takma adı veya görünen ad (aynen)",
                required=True,
                max_length=100
            )
            
            def __init__(self, player_system, first_modal_data):
                super().__init__()
                self.player_system = player_system
                self.first_modal_data = first_modal_data
            
            async def on_submit(self, interaction: discord.Interaction):
                await interaction.response.defer()
                input_data_2 = {
                    "feature_name": self.feature_name.value,
                    "user_name": self.user_name.value
                }
                
                # Merge data from both modals
                input_data = {
                    **self.first_modal_data,
                    **input_data_2
                }
                
                # Continue with character registration
                await self.player_system._process_character_registration(interaction, input_data)
        
        # Button view to show second modal
        class SecondModalButton(discord.ui.View):
            def __init__(self, player_system, first_modal_data):
                super().__init__(timeout=300)
                self.player_system = player_system
                self.first_modal_data = first_modal_data
            
            @discord.ui.button(label="İkinci Aşamaya Geç", style=discord.ButtonStyle.primary)
            async def show_second_modal(self, interaction: discord.Interaction, button: discord.ui.Button):
                second_modal = SecondCharacterModal(self.player_system, self.first_modal_data)
                await interaction.response.send_modal(second_modal)
                self.stop()
        
        # First modal: name, race_name, character_description, zanaat_name, class_name (5 fields)
        class FirstCharacterModal(discord.ui.Modal, title="Karakter Kaydı - 1/2"):
            name = discord.ui.TextInput(
                label="Karakter İsmi",
                placeholder="Örn: Aragorn",
                required=True,
                max_length=100
            )
            race_name = discord.ui.TextInput(
                label="Irk İsmi",
                placeholder="Örn: İnsan",
                required=True,
                max_length=100
            )
            character_description = discord.ui.TextInput(
                label="Karakter Açıklaması",
                placeholder="Karakter hakkında açıklama...",
                required=True,
                max_length=2000,
                style=discord.TextStyle.paragraph
            )
            zanaat_name = discord.ui.TextInput(
                label="Zanaat İsmi (Opsiyonel)",
                placeholder="Boş bırakılabilir",
                required=False,
                max_length=100
            )
            class_name = discord.ui.TextInput(
                label="Sınıf İsmi",
                placeholder="Örn: Savaşçı",
                required=True,
                max_length=100
            )
            
            def __init__(self, player_system):
                super().__init__()
                self.player_system = player_system
            
            async def on_submit(self, interaction: discord.Interaction):
                await interaction.response.defer(ephemeral=True)
                input_data_1 = {
                    "name": self.name.value,
                    "race_name": self.race_name.value,
                    "character_description": self.character_description.value,
                    "zanaat_name": self.zanaat_name.value,
                    "class_name": self.class_name.value
                }
                
                # Send button to open second modal
                button_view = SecondModalButton(self.player_system, input_data_1)
                await interaction.followup.send(
                    "✅ İlk aşama tamamlandı! İkinci aşamaya geçmek için butona tıklayın.",
                    view=button_view,
                    ephemeral=True
                )
        
        # Check admin permission (if needed)
        # Start with first modal
        first_modal = FirstCharacterModal(self)
        await interaction.response.send_modal(first_modal)
        
    async def _process_character_registration(self, interaction: discord.Interaction, input_data: Dict):
        """
        Process character registration with collected input data
        This is called after both modals are completed
        Returns: None (async function)
        """
        # Step 2: Validate race name (case-insensitive)
        race_id = self.race_controller.get_race_id_by_name(input_data["race_name"])
        if not race_id:
            # Error: Race not found - show error message and ask user to retry command
            await interaction.followup.send(
                f"❌ '{input_data['race_name']}' isimli bir ırk bulunamadı. Lütfen komutu tekrar çalıştırın.",
                ephemeral=True
            )
            return
        
        # Step 3: Get race stats
        race = self.race_controller.get_race_by_id(race_id)
        if not race:
            await interaction.followup.send(
                "❌ Irk bilgileri alınamadı.",
                ephemeral=True
            )
            return
        
        # Step 4: Get zanaat ID (if provided)
        zanaat_id = None
        if input_data.get("zanaat_name") and input_data["zanaat_name"].strip():
            zanaat_id = self.zanaat_controller.get_zanaat_id_by_name(input_data["zanaat_name"])
            if not zanaat_id:
                await interaction.followup.send(
                    f"⚠️ '{input_data['zanaat_name']}' isimli bir zanaat bulunamadı. Zanaat olmadan devam ediliyor.",
                    ephemeral=True
                )
        
        # Step 4b: Validate skill (Özellik İsmi = skill name) – must exist in skills table
        feature_name = (input_data.get("feature_name") or "").strip()
        skill_id_for_character = None
        if feature_name:
            skill_id_for_character = self.skill_controller.get_skill_id_by_name(feature_name)
            if not skill_id_for_character:
                await interaction.followup.send(
                    f"❌ '{feature_name}' isimli bir skill skill tablosunda bulunamadı. Kayıt işlemi yapılamadı.",
                    ephemeral=True
                )
                return
            skill_obj = self.skill_controller.get_skill_by_id(skill_id_for_character)
            if not skill_obj:
                await interaction.followup.send(
                    f"❌ Verilen skill (ID: {skill_id_for_character}) skill tablosunda bulunamadı. Kayıt işlemi yapılamadı.",
                    ephemeral=True
                )
                return
        
        # Step 4c: Resolve class_name to class_id (required)
        class_id = self.class_controller.get_class_id_by_name(input_data["class_name"].strip())
        if not class_id:
            await interaction.followup.send(
                f"❌ '{input_data['class_name']}' isimli bir sınıf bulunamadı. Kayıt işlemi yapılamadı.",
                ephemeral=True
            )
            return
        
        # Step 4d: Resolve user_name to member (must find before creating character)
        guild = interaction.guild
        user_name = (input_data.get("user_name") or "").strip()
        member = None
        if guild and user_name:
            member = await self.messenger.find_member_by_name(guild, user_name)
            if not member:
                await interaction.followup.send(
                    f"❌ '{user_name}' isimli kullanıcı bu sunucuda bulunamadı. Karakter oluşturulmadı.\n\n"
                    "**Kullanıcı İsmi** alanına şunlardan birini **aynen** yazın:\n"
                    "• Discord kullanıcı adınız (örn. mehmety)\n"
                    "• Sunucudaki takma adınız (nickname)\n"
                    "• Profil görünen adınız (Display Name)\n\n"
                    "Hâlâ bulunamıyorsa, botun Developer Portal'da **Server Members Intent** açık olmalıdır.",
                    ephemeral=True
                )
                return
        
        # Step 5: Create character data dict
        character_data = {
            "name": input_data["name"],
            "race_id": race_id,
            "zanaat_id": zanaat_id,
            "class_id": class_id,
            "character_description": input_data["character_description"],
            "güc": race.base_güc,
            "hız": race.base_hız,
            "dayanıklılık": race.base_dayanıklılık,
            "mana_deposu": race.base_mana_deposu,
            "zeka": race.base_zeka,
            "büyü_gücü": race.base_büyü_gücü,
            "şans": race.base_şans,
            "total_xp": 0
        }
        
        # Step 6: Create character in database
        try:
            character = self.character_controller.create_character(character_data)
            # Step 6b: Link skill to character in character_skills
            if skill_id_for_character is not None:
                self.character_controller.add_skill_to_character(character.id, skill_id_for_character)
        except Exception as e:
            await interaction.followup.send(
                f"❌ Karakter oluşturulurken hata: {str(e)}",
                ephemeral=True
            )
            return
        
        # Step 7: Role assignment operations (member already resolved in Step 4d)
        if guild and member:
            # Change nickname
            try:
                await self.messenger.change_user_nickname(member, input_data["name"])
            except Exception as e:
                pass
            
            # Add race role
            race_role = self.messenger.find_role_by_name(guild, input_data["race_name"])
            if race_role:
                try:
                    await self.messenger.add_role_to_member(member, race_role)
                except Exception as e:
                    pass
            
            # Add zanaat role (if exists)
            if zanaat_id and input_data.get("zanaat_name"):
                zanaat_role = self.messenger.find_role_by_name(guild, input_data["zanaat_name"])
                if zanaat_role:
                    try:
                        await self.messenger.add_role_to_member(member, zanaat_role)
                    except Exception as e:
                        pass
            
            # Add class role
            class_role = self.messenger.find_role_by_name(guild, input_data["class_name"])
            if class_role:
                try:
                    await self.messenger.add_role_to_member(member, class_role)
                except Exception as e:
                    pass
            # Link Discord user to character in users table (member we found by user_name)
            self.user_controller.upsert_user_character(str(member.id), character.id)
        else:
            # No member resolved (user_name empty or not found): link the command invoker to the character
            self.user_controller.upsert_user_character(str(interaction.user.id), character.id)
        
        # Step 8: Send success message
        await interaction.followup.send(
            f"✅ Karakter '{input_data['name']}' başarıyla kaydedildi!",
            ephemeral=True
        )

    async def show_my_character(self, interaction: discord.Interaction):
        """
        Show the invoking user's registered character (by Discord ID) with details:
        name, description, race, class, zanaat, skills, current_xp, total_xp, stats.
        Returns: None (async function)
        """
        await interaction.response.defer(ephemeral=True)
        discord_id = str(interaction.user.id) if interaction.user else None
        if not discord_id:
            await interaction.followup.send("❌ Kullanıcı bilgisi alınamadı.", ephemeral=True)
            return
        user = self.user_controller.get_user_by_discord_id(discord_id)
        if not user or not user.user_character_id:
            await interaction.followup.send(
                "❌ Kayıtlı karakteriniz yok. Önce `/karakter_kayit` ile karakter oluşturun.",
                ephemeral=True
            )
            return
        character = self.character_controller.get_character_by_id(user.user_character_id)
        if not character:
            await interaction.followup.send(
                "❌ Karakteriniz veritabanında bulunamadı.",
                ephemeral=True
            )
            return
        race_name = "Bilinmiyor"
        if character.race_id:
            race = self.race_controller.get_race_by_id(character.race_id)
            if race:
                race_name = race.name
        zanaat_name = "Yok"
        if character.zanaat_id:
            zanaat = self.zanaat_controller.get_zanaat_by_id(character.zanaat_id)
            if zanaat:
                zanaat_name = zanaat.name
        class_name = "Yok"
        if getattr(character, "class_id", None):
            class_obj = self.class_controller.get_class_by_id(character.class_id)
            if class_obj:
                class_name = class_obj.name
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
            color=0x3498db,
            fields=fields,
            footer=f"Karakter ID: {character.id}"
        )
        await interaction.followup.send(embed=embed, ephemeral=True)

    async def show_skill_tree(self, interaction: discord.Interaction):
        """
        Show the invoking user's character skill tree: character_skills first, then race_skills
        (no duplicate skill_id), then class_skills (no duplicate skill_id). Single combined table.
        Returns: None (async function)
        """
        await interaction.response.defer(ephemeral=True)
        try:
            discord_id = str(interaction.user.id) if interaction.user else None
            if not discord_id:
                await interaction.followup.send("❌ Kullanıcı bilgisi alınamadı.", ephemeral=True)
                return
            user = self.user_controller.get_user_by_discord_id(discord_id)
            if not user or not user.user_character_id:
                await interaction.followup.send(
                    "❌ Kayıtlı karakteriniz yok. Önce `/karakter_kayit` ile karakter oluşturun.",
                    ephemeral=True
                )
                return
            character = self.character_controller.get_character_by_id(user.user_character_id)
            if not character:
                await interaction.followup.send(
                    "❌ Karakteriniz veritabanında bulunamadı.",
                    ephemeral=True
                )
                return
            seen = set()
            skill_entries = []
            char_skills = self.db.fetch_all("SELECT skill_id FROM character_skills WHERE character_id = ?", (character.id,))
            for row in char_skills:
                sid = row["skill_id"]
                if sid not in seen:
                    seen.add(sid)
                    skill_entries.append((sid, None))
            if getattr(character, "race_id", None):
                race_skills = self.db.fetch_all(
                    "SELECT skill_id, blocked_skill_id FROM race_skills WHERE race_id = ?",
                    (character.race_id,)
                )
                for row in race_skills:
                    sid = row["skill_id"]
                    if sid not in seen:
                        seen.add(sid)
                        skill_entries.append((sid, row["blocked_skill_id"]))
            if getattr(character, "class_id", None):
                class_skills = self.db.fetch_all(
                    "SELECT skill_id, blocked_skill_id FROM class_skills WHERE class_id = ?",
                    (character.class_id,)
                )
                for row in class_skills:
                    sid = row["skill_id"]
                    if sid not in seen:
                        seen.add(sid)
                        skill_entries.append((sid, row["blocked_skill_id"]))
            lines = []
            for i, (sid, blocked_skill_id) in enumerate(skill_entries, 1):
                skill_obj = self.skill_controller.get_skill_by_id(sid)
                name = skill_obj.name if skill_obj else f"ID:{sid}"
                xp = getattr(skill_obj, "xp", 0) if skill_obj else 0
                if blocked_skill_id is not None:
                    blocked_obj = self.skill_controller.get_skill_by_id(blocked_skill_id)
                    blocked_str = blocked_obj.name if blocked_obj else f"ID:{blocked_skill_id}"
                else:
                    blocked_str = "—"
                lines.append(f"**{i}. {name}**\n   ID: {sid} | XP: {xp} | Blocked: {blocked_str}")
            table_value = "\n\n".join(lines) if lines else "—"
            # Discord embed field value limit is 1024 characters
            EMBED_FIELD_VALUE_MAX = 1024
            if len(table_value) > EMBED_FIELD_VALUE_MAX:
                table_value = table_value[:EMBED_FIELD_VALUE_MAX - 20] + "\n\n… (liste kısaltıldı)"
            embed = self.messenger.create_embed(
                title=f"🌳 Skill Tree — {character.name}",
                description="Karakter, ırk ve sınıf skill'leri (tekrarsız). İsim, ID, XP, Blocked skill.",
                color=0x2ecc71,
                fields=[{"name": "Skill listesi", "value": table_value, "inline": False}],
                footer=f"Karakter ID: {character.id}"
            )
            await interaction.followup.send(embed=embed, ephemeral=True)
        except Exception as e:
            try:
                await interaction.followup.send(
                    f"❌ Skill tree yüklenirken hata: {str(e)}",
                    ephemeral=True
                )
            except Exception:
                pass

    async def show_inventory(self, interaction: discord.Interaction):
        """
        Show the invoking user's character inventory (character_envanter by character_id).
        Items are listed with name and quantity (same item_id aggregated).
        Returns: None (async function)
        """
        await interaction.response.defer(ephemeral=True)
        discord_id = str(interaction.user.id) if interaction.user else None
        if not discord_id:
            await interaction.followup.send("❌ Kullanıcı bilgisi alınamadı.", ephemeral=True)
            return
        user = self.user_controller.get_user_by_discord_id(discord_id)
        if not user or not user.user_character_id:
            await interaction.followup.send(
                "❌ Kayıtlı karakteriniz yok. Önce `/karakter_kayit` ile karakter oluşturun.",
                ephemeral=True
            )
            return
        character = self.character_controller.get_character_by_id(user.user_character_id)
        if not character:
            await interaction.followup.send(
                "❌ Karakteriniz veritabanında bulunamadı.",
                ephemeral=True
            )
            return
        rows = self.character_envanter_controller.get_inventory_by_character_id(character.id)
        lines = []
        for row in rows:
            item_id = row["item_id"]
            quantity = row["quantity"]
            item = self.item_controller.get_item_by_id(item_id)
            name = item.name if item else f"(ID: {item_id})"
            lines.append(f"• **{name}** x{quantity}")
        inventory_value = "\n".join(lines) if lines else "*Envanter boş.*"
        embed = self.messenger.create_embed(
            title=f"🎒 Envanter — {character.name}",
            description=inventory_value,
            color=0x2ecc71,
            footer=f"Karakter ID: {character.id}"
        )
        await interaction.followup.send(embed=embed, ephemeral=True)

    async def use_item(self, interaction: discord.Interaction, item_identifier: str):
        """
        Use one instance of an item from the invoking user's character inventory.
        item_identifier: item name (case-insensitive) or item ID.
        If item is in inventory, removes one and sends "Eşya kullanıldı."; otherwise sends error.
        Returns: None (async function)
        """
        await interaction.response.defer(ephemeral=True)
        discord_id = str(interaction.user.id) if interaction.user else None
        if not discord_id:
            await interaction.followup.send("❌ Kullanıcı bilgisi alınamadı.", ephemeral=True)
            return
        user = self.user_controller.get_user_by_discord_id(discord_id)
        if not user or not user.user_character_id:
            await interaction.followup.send(
                "❌ Kayıtlı karakteriniz yok. Önce `/karakter_kayit` ile karakter oluşturun.",
                ephemeral=True
            )
            return
        character = self.character_controller.get_character_by_id(user.user_character_id)
        if not character:
            await interaction.followup.send(
                "❌ Karakteriniz veritabanında bulunamadı.",
                ephemeral=True
            )
            return
        raw = (item_identifier or "").strip()
        if not raw:
            await interaction.followup.send(
                "❌ Eşya ismi veya ID girin.",
                ephemeral=True
            )
            return
        item_id = None
        try:
            item_id = int(raw)
        except ValueError:
            item_id = self.item_controller.get_item_id_by_name(raw)
        if not item_id:
            await interaction.followup.send(
                f"❌ '{raw}' isimli veya ID'li bir eşya bulunamadı.",
                ephemeral=True
            )
            return
        used = self.character_envanter_controller.use_item(character.id, item_id)
        if not used:
            item = self.item_controller.get_item_by_id(item_id)
            name = item.name if item else raw
            await interaction.followup.send(
                f"❌ Envanterinizde **{name}** bulunmuyor veya adedi 0.",
                ephemeral=True
            )
            return
        item = self.item_controller.get_item_by_id(item_id)
        name = item.name if item else str(item_id)
        await interaction.followup.send(
            f"✅ **{name}** kullanıldı.",
            ephemeral=True
        )

    async def unlock_skill(self, interaction: discord.Interaction, skill_identifier: str):
        """
        Unlock a skill for the invoking user's character. Checks: skill XP > 0, character current_xp >= skill xp,
        skill not already in character_skills, skill in character's tree (race or class), any blocked_skill present in character.
        Returns: None (async function)
        """
        await interaction.response.defer(ephemeral=True)
        discord_id = str(interaction.user.id) if interaction.user else None
        if not discord_id:
            await interaction.followup.send("❌ Kullanıcı bilgisi alınamadı.", ephemeral=True)
            return
        user = self.user_controller.get_user_by_discord_id(discord_id)
        if not user or not user.user_character_id:
            await interaction.followup.send(
                "❌ Kayıtlı karakteriniz yok. Önce `/karakter_kayit` ile karakter oluşturun.",
                ephemeral=True
            )
            return
        character = self.character_controller.get_character_by_id(user.user_character_id)
        if not character:
            await interaction.followup.send(
                "❌ Karakteriniz veritabanında bulunamadı.",
                ephemeral=True
            )
            return
        raw = (skill_identifier or "").strip()
        if not raw:
            await interaction.followup.send(
                "❌ Skill ismi veya ID girin.",
                ephemeral=True
            )
            return
        skill_id = None
        try:
            skill_id = int(raw)
        except ValueError:
            skill_id = self.skill_controller.get_skill_id_by_name(raw)
        if not skill_id:
            await interaction.followup.send(
                f"❌ '{raw}' isimli veya ID'li bir skill bulunamadı.",
                ephemeral=True
            )
            return
        skill = self.skill_controller.get_skill_by_id(skill_id)
        if not skill:
            await interaction.followup.send(
                f"❌ Skill (ID: {skill_id}) bulunamadı.",
                ephemeral=True
            )
            return
        skill_xp = getattr(skill, "xp", 0)
        if skill_xp == 0:
            await interaction.followup.send(
                "❌ Bu skill açılamaz (XP maliyeti 0).",
                ephemeral=True
            )
            return
        current_xp = getattr(character, "current_xp", 0)
        if current_xp < skill_xp:
            await interaction.followup.send(
                f"❌ Yeterli XP yok. **{skill.name}** için gerekli: {skill_xp}, mevcut: {current_xp}.",
                ephemeral=True
            )
            return
        has_already = self.db.fetch_one(
            "SELECT 1 FROM character_skills WHERE character_id = ? AND skill_id = ?",
            (character.id, skill_id)
        )
        if has_already:
            await interaction.followup.send(
                f"❌ **{skill.name}** zaten açık.",
                ephemeral=True
            )
            return
        in_race = False
        in_class = False
        if getattr(character, "race_id", None):
            r = self.db.fetch_one("SELECT 1 FROM race_skills WHERE race_id = ? AND skill_id = ?", (character.race_id, skill_id))
            in_race = r is not None
        if getattr(character, "class_id", None):
            c = self.db.fetch_one("SELECT 1 FROM class_skills WHERE class_id = ? AND skill_id = ?", (character.class_id, skill_id))
            in_class = c is not None
        if not in_race and not in_class:
            await interaction.followup.send(
                f"❌ **{skill.name}** karakterinize açık değil (ırk veya sınıf skill listesinde yok).",
                ephemeral=True
            )
            return
        blocked_ids = []
        if getattr(character, "race_id", None):
            rows = self.db.fetch_all(
                "SELECT blocked_skill_id FROM race_skills WHERE race_id = ? AND skill_id = ? AND blocked_skill_id IS NOT NULL",
                (character.race_id, skill_id)
            )
            for row in rows:
                bid = row["blocked_skill_id"]
                if bid is not None and bid not in blocked_ids:
                    blocked_ids.append(bid)
        if getattr(character, "class_id", None):
            rows = self.db.fetch_all(
                "SELECT blocked_skill_id FROM class_skills WHERE class_id = ? AND skill_id = ? AND blocked_skill_id IS NOT NULL",
                (character.class_id, skill_id)
            )
            for row in rows:
                bid = row["blocked_skill_id"]
                if bid is not None and bid not in blocked_ids:
                    blocked_ids.append(bid)
        for blocked_id in blocked_ids:
            has_blocked = self.db.fetch_one(
                "SELECT 1 FROM character_skills WHERE character_id = ? AND skill_id = ?",
                (character.id, blocked_id)
            )
            if not has_blocked:
                blocked_skill = self.skill_controller.get_skill_by_id(blocked_id)
                blocked_name = blocked_skill.name if blocked_skill else f"ID:{blocked_id}"
                await interaction.followup.send(
                    f"❌ **{skill.name}** açmak için önce **{blocked_name}** skill'ini açmanız gerekir.",
                    ephemeral=True
                )
                return
        success = self.character_controller.add_skill_to_character(character.id, skill_id)
        if not success:
            await interaction.followup.send(
                f"❌ **{skill.name}** eklenirken hata oluştu.",
                ephemeral=True
            )
            return
        await interaction.followup.send(
            f"✅ **{skill.name}** skill'i açıldı.",
            ephemeral=True
        )
