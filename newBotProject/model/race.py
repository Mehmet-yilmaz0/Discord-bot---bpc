"""
Race model for SQLite database
"""
from typing import Optional


class Race:
    """Race model representing a D&D race"""
    
    TABLE_NAME = "races"
    
    def __init__(
        self,
        id: Optional[int] = None,
        name: str = "",
        description: str = "",
        base_güc: int = 0,
        base_hız: int = 0,
        base_dayanıklılık: int = 0,
        base_mana_deposu: int = 0,
        base_zeka: int = 5,
        base_büyü_gücü: int = 5,
        base_şans: int = 5
    ):
        """
        Initialize Race instance
        """
        self.id = id
        self.name = name
        self.description = description
        self.base_güc = base_güc
        self.base_hız = base_hız
        self.base_dayanıklılık = base_dayanıklılık
        self.base_mana_deposu = base_mana_deposu
        self.base_zeka = base_zeka
        self.base_büyü_gücü = base_büyü_gücü
        self.base_şans = base_şans
    
    @staticmethod
    def get_create_table_sql() -> str:
        """
        Returns SQL CREATE TABLE statement for races table
        Returns: str - SQL CREATE TABLE statement
        """
        return """
        CREATE TABLE IF NOT EXISTS races (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            base_güc INTEGER DEFAULT 0,
            base_hız INTEGER DEFAULT 0,
            base_dayanıklılık INTEGER DEFAULT 0,
            base_mana_deposu INTEGER DEFAULT 0,
            base_zeka INTEGER DEFAULT 5,
            base_büyü_gücü INTEGER DEFAULT 5,
            base_şans INTEGER DEFAULT 5
        )
        """
    
    def to_dict(self) -> dict:
        """
        Convert Race instance to dictionary
        Returns: dict - Race data as dictionary
        """
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "base_güc": self.base_güc,
            "base_hız": self.base_hız,
            "base_dayanıklılık": self.base_dayanıklılık,
            "base_mana_deposu": self.base_mana_deposu,
            "base_zeka": self.base_zeka,
            "base_büyü_gücü": self.base_büyü_gücü,
            "base_şans": self.base_şans
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "Race":
        """
        Create Race instance from dictionary
        Returns: Race - Race instance
        """
        return cls(
            id=data.get("id"),
            name=data.get("name", ""),
            description=data.get("description", ""),
            base_güc=data.get("base_güc", 0),
            base_hız=data.get("base_hız", 0),
            base_dayanıklılık=data.get("base_dayanıklılık", 0),
            base_mana_deposu=data.get("base_mana_deposu", 0),
            base_zeka=data.get("base_zeka", 5),
            base_büyü_gücü=data.get("base_büyü_gücü", 5),
            base_şans=data.get("base_şans", 5)
        )
