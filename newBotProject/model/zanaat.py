"""
Zanaat model for SQLite database
"""
from typing import Optional


class Zanaat:
    """Zanaat model representing a D&D craft/profession"""
    
    TABLE_NAME = "zanaatlar"
    
    def __init__(
        self,
        id: Optional[int] = None,
        name: str = ""
    ):
        """
        Initialize Zanaat instance
        """
        self.id = id
        self.name = name
    
    @staticmethod
    def get_create_table_sql() -> str:
        """
        Returns SQL CREATE TABLE statement for zanaatlar table
        Returns: str - SQL CREATE TABLE statement
        """
        return """
        CREATE TABLE IF NOT EXISTS zanaatlar (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL
        )
        """
    
    def to_dict(self) -> dict:
        """
        Convert Zanaat instance to dictionary
        Returns: dict - Zanaat data as dictionary
        """
        return {
            "id": self.id,
            "name": self.name
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "Zanaat":
        """
        Create Zanaat instance from dictionary
        Returns: Zanaat - Zanaat instance
        """
        return cls(
            id=data.get("id"),
            name=data.get("name", "")
        )
