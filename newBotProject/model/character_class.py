"""
CharacterClass junction table model for SQLite database
"""
from typing import Optional


class CharacterClass:
    """Junction table model for Character-Class many-to-many relationship"""
    
    TABLE_NAME = "character_classes"
    
    def __init__(
        self,
        character_id: int,
        class_id: int
    ):
        """
        Initialize CharacterClass instance
        """
        self.character_id = character_id
        self.class_id = class_id
    
    @staticmethod
    def get_create_table_sql() -> str:
        """
        Returns SQL CREATE TABLE statement for character_classes table
        Returns: str - SQL CREATE TABLE statement
        """
        return """
        CREATE TABLE IF NOT EXISTS character_classes (
            character_id INTEGER NOT NULL,
            class_id INTEGER NOT NULL,
            PRIMARY KEY (character_id, class_id),
            FOREIGN KEY (character_id) REFERENCES characters(id),
            FOREIGN KEY (class_id) REFERENCES classes(id)
        )
        """
    
    def to_dict(self) -> dict:
        """
        Convert CharacterClass instance to dictionary
        Returns: dict - CharacterClass data as dictionary
        """
        return {
            "character_id": self.character_id,
            "class_id": self.class_id
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "CharacterClass":
        """
        Create CharacterClass instance from dictionary
        Returns: CharacterClass - CharacterClass instance
        """
        return cls(
            character_id=data.get("character_id"),
            class_id=data.get("class_id")
        )
