"""
Skill model for SQLite database
"""
from typing import Optional


class Skill:
    """Skill model representing a D&D skill"""
    
    TABLE_NAME = "skills"
    
    def __init__(
        self,
        id: Optional[int] = None,
        name: str = "",
        description: str = "",
        min_version: str = "",
        max_version: str = "",
        xp: int = 0
    ):
        """
        Initialize Skill instance
        """
        self.id = id
        self.name = name
        self.description = description
        self.min_version = min_version
        self.max_version = max_version
        self.xp = xp
    
    @staticmethod
    def get_create_table_sql() -> str:
        """
        Returns SQL CREATE TABLE statement for skills table
        Returns: str - SQL CREATE TABLE statement
        """
        return """
        CREATE TABLE IF NOT EXISTS skills (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            min_version TEXT,
            max_version TEXT,
            xp INTEGER DEFAULT 0
        )
        """
    
    def to_dict(self) -> dict:
        """
        Convert Skill instance to dictionary
        Returns: dict - Skill data as dictionary
        """
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "min_version": self.min_version,
            "max_version": self.max_version,
            "xp": self.xp
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "Skill":
        """
        Create Skill instance from dictionary
        Returns: Skill - Skill instance
        """
        return cls(
            id=data.get("id"),
            name=data.get("name", ""),
            description=data.get("description", ""),
            min_version=data.get("min_version", ""),
            max_version=data.get("max_version", ""),
            xp=data.get("xp", 0)
        )
