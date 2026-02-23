"""
Discord System - Dynamic input collector, form builder, and message utilities
"""
import discord
from discord.ext import commands
from typing import Optional, Dict, List, Any, Union


class DiscordMessenger:
    """Discord message utilities, dynamic input collector, and form builder"""
    
    def __init__(self, bot: commands.Bot):
        """
        Initialize DiscordMessenger instance
        """
        self.bot = bot
    
    # ==================== MESSAGE UTILITIES ====================
    
    async def send_message(
        self,
        channel: discord.TextChannel,
        content: Optional[str] = None,
        embed: Optional[discord.Embed] = None,
        delete_after: Optional[float] = None
    ) -> discord.Message:
        """
        Send a message to channel
        Returns: discord.Message
        """
        return await channel.send(
            content=content,
            embed=embed,
            delete_after=delete_after
        )
    
    async def reply(
        self,
        message: discord.Message,
        content: Optional[str] = None,
        embed: Optional[discord.Embed] = None,
        mention_author: bool = False
    ) -> discord.Message:
        """
        Reply to a message
        Returns: discord.Message
        """
        return await message.reply(
            content=content,
            embed=embed,
            mention_author=mention_author
        )
    
    async def edit_message(
        self,
        message: discord.Message,
        content: Optional[str] = None,
        embed: Optional[discord.Embed] = None
    ) -> discord.Message:
        """
        Edit a message
        Returns: discord.Message
        """
        return await message.edit(
            content=content,
            embed=embed
        )
    
    async def send_dm(
        self,
        user: Union[discord.User, discord.Member],
        content: Optional[str] = None,
        embed: Optional[discord.Embed] = None
    ) -> discord.Message:
        """
        Send direct message to user
        Returns: discord.Message
        """
        return await user.send(content=content, embed=embed)
    
    async def delete_message(self, message: discord.Message):
        """
        Delete a message
        Returns: None
        """
        await message.delete()
    
    async def add_reaction(self, message: discord.Message, emoji: Union[str, discord.Emoji]):
        """
        Add reaction to message
        Returns: None
        """
        await message.add_reaction(emoji)
    
    async def send_ephemeral_response(
        self,
        interaction: discord.Interaction,
        content: Optional[str] = None,
        embed: Optional[discord.Embed] = None
    ):
        """
        Send ephemeral response message (only visible to user who triggered interaction)
        Returns: None
        """
        await interaction.response.send_message(
            content=content,
            embed=embed,
            ephemeral=True
        )
    
    async def send_ephemeral_followup(
        self,
        interaction: discord.Interaction,
        content: Optional[str] = None,
        embed: Optional[discord.Embed] = None
    ) -> discord.WebhookMessage:
        """
        Send ephemeral follow-up message
        Returns: discord.WebhookMessage
        """
        return await interaction.followup.send(
            content=content,
            embed=embed,
            ephemeral=True
        )
    
    # ==================== EMBED BUILDER ====================
    
    def create_embed(
        self,
        title: Optional[str] = None,
        description: Optional[str] = None,
        color: int = 0x3498db,
        fields: Optional[List[Dict[str, Any]]] = None,
        footer: Optional[str] = None,
        thumbnail: Optional[str] = None,
        image: Optional[str] = None
    ) -> discord.Embed:
        """
        Create a Discord embed
        fields: [{"name": str, "value": str, "inline": bool}]
        Returns: discord.Embed
        """
        embed = discord.Embed(
            title=title,
            description=description,
            color=color
        )
        
        if fields:
            for field in fields:
                embed.add_field(
                    name=field.get("name", ""),
                    value=field.get("value", "-"),
                    inline=field.get("inline", False)
                )
        
        if footer:
            embed.set_footer(text=footer)
        
        if thumbnail:
            embed.set_thumbnail(url=thumbnail)
        
        if image:
            embed.set_image(url=image)
        
        return embed
    
    def create_form_embed(
        self,
        title: str,
        fields: List[Dict[str, Any]],
        description: Optional[str] = None,
        color: int = 0x3498db
    ) -> discord.Embed:
        """
        Create a form/table embed with fields
        fields: [{"name": "Field Name", "value": "Field Value or placeholder", "inline": bool}]
        Returns: discord.Embed
        """
        return self.create_embed(title=title, description=description, color=color, fields=fields)
    
    # ==================== DYNAMIC INPUT COLLECTOR ====================
    
    async def collect_dynamic_input(
        self,
        interaction: discord.Interaction,
        title: str,
        field_names: List[str],
        field_labels: Optional[List[str]] = None,
        field_placeholders: Optional[List[str]] = None,
        field_required: Optional[List[bool]] = None,
        field_defaults: Optional[List[str]] = None,
        field_max_lengths: Optional[List[int]] = None
    ) -> Optional[Dict[str, str]]:
        """
        Collect dynamic input via modal
        field_names: ["name", "description", "skill_id"] - result dict keys
        Returns: Dict[str, str] with collected values or None if cancelled
        """
        class DynamicInputModal(discord.ui.Modal):
            def __init__(self):
                super().__init__(title=title)
                self.values = {}
                for i, field_name in enumerate(field_names):
                    label = (field_labels[i] if field_labels and i < len(field_labels) 
                            else field_name.replace("_", " ").title())
                    placeholder = (field_placeholders[i] if field_placeholders and i < len(field_placeholders) 
                                  else f"{label} girin...")
                    required = (field_required[i] if field_required and i < len(field_required) 
                               else True)
                    default = (field_defaults[i] if field_defaults and i < len(field_defaults) 
                              else "")
                    max_length = (field_max_lengths[i] if field_max_lengths and i < len(field_max_lengths) 
                                 else 4000)
                    
                    input_field = discord.ui.TextInput(
                        label=label,
                        placeholder=placeholder,
                        default=default,
                        required=required,
                        max_length=max_length
                    )
                    self.add_item(input_field)
            
            async def on_submit(self, interaction: discord.Interaction):
                self.values = {
                    field_names[i]: item.value 
                    for i, item in enumerate(self.children)
                }
                await interaction.response.defer()
            
            async def on_error(self, interaction: discord.Interaction, error: Exception):
                await interaction.response.send_message(
                    f"❌ Bir hata oluştu: {str(error)}"
                )
        
        modal = DynamicInputModal()
        try:
            await interaction.response.send_modal(modal)
        except Exception as e:
            # If modal send fails, try to send error message
            try:
                await interaction.response.send_message(f"❌ Modal gönderilemedi: {str(e)}")
            except Exception as e2:
                pass
            return None
        
        try:
            import asyncio
            await asyncio.wait_for(modal.wait(), timeout=300.0)
            return modal.values if hasattr(modal, 'values') and modal.values else None
        except asyncio.TimeoutError:
            return None
        except Exception as e:
            return None
    
    # ==================== HELPER METHODS ====================
    
    async def send_error(
        self,
        channel: discord.TextChannel,
        message: str,
        delete_after: Optional[float] = None
    ):
        """
        Send error message
        Returns: discord.Message
        """
        embed = self.create_embed(
            title="❌ Hata",
            description=message,
            color=0xe74c3c
        )
        return await self.send_message(channel, embed=embed, delete_after=delete_after)
    
    async def send_success(
        self,
        channel: discord.TextChannel,
        message: str,
        delete_after: Optional[float] = None
    ):
        """
        Send success message
        Returns: discord.Message
        """
        embed = self.create_embed(
            title="✅ Başarılı",
            description=message,
            color=0x2ecc71
        )
        return await self.send_message(channel, embed=embed, delete_after=delete_after)
    
    async def send_warning(
        self,
        channel: discord.TextChannel,
        message: str,
        delete_after: Optional[float] = None
    ):
        """
        Send warning message
        Returns: discord.Message
        """
        embed = self.create_embed(
            title="⚠️ Uyarı",
            description=message,
            color=0xf39c12
        )
        return await self.send_message(channel, embed=embed, delete_after=delete_after)
    
    async def send_info(
        self,
        channel: discord.TextChannel,
        message: str,
        delete_after: Optional[float] = None
    ):
        """
        Send info message
        Returns: discord.Message
        """
        embed = self.create_embed(
            title="ℹ️ Bilgi",
            description=message,
            color=0x3498db
        )
        return await self.send_message(channel, embed=embed, delete_after=delete_after)
    
    # ==================== ROLE AND NICKNAME UTILITIES ====================
    
    def find_role_by_name(self, guild: discord.Guild, role_name: str) -> Optional[discord.Role]:
        """
        Find a role in guild by name (case-insensitive)
        Returns: Optional[discord.Role] - Role object or None if not found
        """
        for role in guild.roles:
            if role.name.lower() == role_name.lower():
                return role
        return None
    
    async def change_user_nickname(self, member: discord.Member, nickname: str) -> None:
        """
        Change user's nickname in the guild
        Returns: None (async function)
        """
        await member.edit(nick=nickname)
    
    async def add_role_to_member(self, member: discord.Member, role: discord.Role) -> None:
        """
        Add a role to a member
        Returns: None (async function)
        """
        await member.add_roles(role)
    
    def parse_user_mention(
        self,
        mention_string: str,
        guild: discord.Guild
    ) -> Optional[discord.Member]:
        """
        Parse user mention string to get Member object
        Supports formats: @username, <@123456789>, <@!123456789>
        Returns: Optional[discord.Member] - Member object or None if not found
        """
        import re
        
        # Remove @ if present at the start
        mention_string = mention_string.strip().lstrip('@')
        
        # Try to extract user ID from mention format: <@123456789> or <@!123456789>
        mention_match = re.search(r'<@!?(\d+)>', mention_string)
        if mention_match:
            user_id = int(mention_match.group(1))
            return guild.get_member(user_id)
        
        # Try direct ID
        try:
            user_id = int(mention_string)
            return guild.get_member(user_id)
        except ValueError:
            pass
        
        # Try to find by username or display name
        mention_lower = mention_string.lower()
        for member in guild.members:
            if (member.name.lower() == mention_lower or 
                (member.display_name and member.display_name.lower() == mention_lower) or
                (member.global_name and member.global_name.lower() == mention_lower)):
                return member
        
        return None
    
    async def find_member_by_name(
        self,
        guild: discord.Guild,
        username: str
    ) -> Optional[discord.Member]:
        """
        Find member by username (case-insensitive).
        Matches: Discord username (name), server nickname (nick), display_name, or global_name.
        Returns: Optional[discord.Member] - Member object or None if not found
        """
        username_lower = username.strip().lower()
        for member in guild.members:
            if member.name.lower() == username_lower:
                return member
            if member.display_name and member.display_name.lower() == username_lower:
                return member
            if getattr(member, "global_name", None) and member.global_name.lower() == username_lower:
                return member
            if getattr(member, "nick", None) and member.nick and member.nick.lower() == username_lower:
                return member
        return None