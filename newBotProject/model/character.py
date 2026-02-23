"""
Character model for SQLite database
"""
from typing import Optional


class Character:
    """Character model representing a D&D character"""
    
    TABLE_NAME = "characters"
    
    def __init__(
        self,
        id: Optional[int] = None,
        name: str = "",
        race_id: Optional[int] = None,
        zanaat_id: Optional[int] = None,
        class_id: Optional[int] = None,
        character_description: str = "",
        güc: int = 0,
        hız: int = 0,
        dayanıklılık: int = 0,
        mana_deposu: int = 0,
        zeka: int = 5,
        büyü_gücü: int = 5,
        şans: int = 5,
        current_xp: int = 0,
        total_xp: int = 0
    ):
        """
        Initialize Character instance
        """
        self.id = id
        self.name = name
        self.race_id = race_id
        self.zanaat_id = zanaat_id
        self.class_id = class_id
        self.character_description = character_description
        self.güc = güc
        self.hız = hız
        self.dayanıklılık = dayanıklılık
        self.mana_deposu = mana_deposu
        self.zeka = zeka
        self.büyü_gücü = büyü_gücü
        self.şans = şans
        self.current_xp = current_xp
        self.total_xp = total_xp
    
    @staticmethod
    def get_create_table_sql() -> str:
        """
        Returns SQL CREATE TABLE statement for characters table
        Returns: str - SQL CREATE TABLE statement
        """
        return """
        CREATE TABLE IF NOT EXISTS characters (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            race_id INTEGER,
            zanaat_id INTEGER,
            class_id INTEGER,
            character_description TEXT,
            güc INTEGER DEFAULT 0,
            hız INTEGER DEFAULT 0,
            dayanıklılık INTEGER DEFAULT 0,
            mana_deposu INTEGER DEFAULT 0,
            zeka INTEGER DEFAULT 5,
            büyü_gücü INTEGER DEFAULT 5,
            şans INTEGER DEFAULT 5,
            current_xp INTEGER DEFAULT 0,
            total_xp INTEGER DEFAULT 0,
            FOREIGN KEY (race_id) REFERENCES races(id),
            FOREIGN KEY (zanaat_id) REFERENCES zanaatlar(id),
            FOREIGN KEY (class_id) REFERENCES classes(id)
        )
        """
    
    def to_dict(self) -> dict:
        """
        Convert Character instance to dictionary
        Returns: dict - Character data as dictionary
        """
        return {
            "id": self.id,
            "name": self.name,
            "race_id": self.race_id,
            "zanaat_id": self.zanaat_id,
            "class_id": self.class_id,
            "character_description": self.character_description,
            "güc": self.güc,
            "hız": self.hız,
            "dayanıklılık": self.dayanıklılık,
            "mana_deposu": self.mana_deposu,
            "zeka": self.zeka,
            "büyü_gücü": self.büyü_gücü,
            "şans": self.şans,
            "current_xp": self.current_xp,
            "total_xp": self.total_xp
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "Character":
        """
        Create Character instance from dictionary
        Returns: Character - Character instance
        """
        return cls(
            id=data.get("id"),
            name=data.get("name", ""),
            race_id=data.get("race_id"),
            zanaat_id=data.get("zanaat_id"),
            class_id=data.get("class_id"),
            character_description=data.get("character_description", ""),
            güc=data.get("güc", 0),
            hız=data.get("hız", 0),
            dayanıklılık=data.get("dayanıklılık", 0),
            mana_deposu=data.get("mana_deposu", 0),
            zeka=data.get("zeka", 5),
            büyü_gücü=data.get("büyü_gücü", 5),
            şans=data.get("şans", 5),
            current_xp=data.get("current_xp", 0),
            total_xp=data.get("total_xp", 0)
        )
