"""
Item model for SQLite database
"""
from typing import Optional


class Item:
    """Item model representing a D&D item"""
    
    TABLE_NAME = "items"
    
    def __init__(
        self,
        id: Optional[int] = None,
        name: str = "",
        description: str = ""
    ):
        """
        Initialize Item instance
        """
        self.id = id
        self.name = name
        self.description = description
    
    @staticmethod
    def get_create_table_sql() -> str:
        """
        Returns SQL CREATE TABLE statement for items table
        Returns: str - SQL CREATE TABLE statement
        """
        return """
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT
        )
        """
    
    def to_dict(self) -> dict:
        """
        Convert Item instance to dictionary
        Returns: dict - Item data as dictionary
        """
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "Item":
        """
        Create Item instance from dictionary
        Returns: Item - Item instance
        """
        return cls(
            id=data.get("id"),
            name=data.get("name", ""),
            description=data.get("description", "")
        )
