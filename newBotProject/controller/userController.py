"""
User Controller
"""
from typing import Optional
from database import Database
from model.user import User


class UserController:
    """Controller for User model operations"""
    
    def __init__(self, db: Database):
        """
        Initialize UserController with database instance
        """
        self.db = db
    
    def get_user_by_id(self, user_id: int) -> Optional[User]:
        """
        Get user by ID
        Returns: Optional[User] - User instance or None if not found
        """
        query = "SELECT * FROM users WHERE user_id = ?"
        row = self.db.fetch_one(query, (user_id,))
        if row:
            return User.from_dict(dict(row))
        return None

    def get_user_by_discord_id(self, discord_id: str) -> Optional[User]:
        """
        Get user by Discord ID (user_discord_id).
        Returns: Optional[User] - User instance or None if not found
        """
        query = "SELECT * FROM users WHERE user_discord_id = ?"
        row = self.db.fetch_one(query, (str(discord_id),))
        if row:
            return User.from_dict(dict(row))
        return None

    def upsert_user_character(self, discord_id: str, character_id: int) -> bool:
        """
        Insert or update user record: link discord_id to character_id.
        If a row with user_discord_id exists, updates user_character_id; otherwise inserts.
        Returns: bool - True if successful
        """
        discord_id = str(discord_id)
        existing = self.get_user_by_discord_id(discord_id)
        try:
            if existing:
                self.db.execute(
                    "UPDATE users SET user_character_id = ? WHERE user_discord_id = ?",
                    (character_id, discord_id)
                )
            else:
                self.db.execute(
                    "INSERT INTO users (user_discord_id, user_character_id) VALUES (?, ?)",
                    (discord_id, character_id)
                )
            return True
        except Exception:
            return False

    def get_all_users(self) -> list:
        """
        Get all users with id and discord_id
        Returns: list - List of dicts with 'id' (user_id), 'discord_id', and 'character_id' keys
        """
        query = "SELECT user_id, user_discord_id, user_character_id FROM users ORDER BY user_id"
        rows = self.db.fetch_all(query)
        return [{"id": row["user_id"], "discord_id": row["user_discord_id"], "character_id": row["user_character_id"]} for row in rows]