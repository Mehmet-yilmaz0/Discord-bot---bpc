"""
User model for SQLite database
"""
from typing import Optional


class User:
    """User model representing a Discord user"""
    
    TABLE_NAME = "users"
    
    def __init__(
        self,
        user_id: Optional[int] = None,
        user_discord_id: str = "",
        user_character_id: Optional[int] = None
    ):
        """
        Initialize User instance
        """
        self.user_id = user_id
        self.user_discord_id = user_discord_id
        self.user_character_id = user_character_id
    
    @staticmethod
    def get_create_table_sql() -> str:
        """
        Returns SQL CREATE TABLE statement for users table
        Returns: str - SQL CREATE TABLE statement
        """
        return """
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_discord_id TEXT NOT NULL,
            user_character_id INTEGER,
            FOREIGN KEY (user_character_id) REFERENCES characters(id)
        )
        """
    
    def to_dict(self) -> dict:
        """
        Convert User instance to dictionary
        Returns: dict - User data as dictionary
        """
        return {
            "user_id": self.user_id,
            "user_discord_id": self.user_discord_id,
            "user_character_id": self.user_character_id
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "User":
        """
        Create User instance from dictionary
        Returns: User - User instance
        """
        return cls(
            user_id=data.get("user_id"),
            user_discord_id=data.get("user_discord_id", ""),
            user_character_id=data.get("user_character_id")
        )
