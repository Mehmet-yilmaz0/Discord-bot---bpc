"""
Class model for SQLite database
"""
from typing import Optional


class Class:
    """Class model representing a D&D class"""
    
    TABLE_NAME = "classes"
    
    def __init__(
        self,
        id: Optional[int] = None,
        name: str = "",
        description: str = ""
    ):
        """
        Initialize Class instance
        """
        self.id = id
        self.name = name
        self.description = description
    
    @staticmethod
    def get_create_table_sql() -> str:
        """
        Returns SQL CREATE TABLE statement for classes table
        Returns: str - SQL CREATE TABLE statement
        """
        return """
        CREATE TABLE IF NOT EXISTS classes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT
        )
        """
    
    def to_dict(self) -> dict:
        """
        Convert Class instance to dictionary
        Returns: dict - Class data as dictionary
        """
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "Class":
        """
        Create Class instance from dictionary
        Returns: Class - Class instance
        """
        return cls(
            id=data.get("id"),
            name=data.get("name", ""),
            description=data.get("description", "")
        )
