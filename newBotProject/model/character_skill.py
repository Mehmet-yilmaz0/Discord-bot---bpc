"""
CharacterSkill junction table model for SQLite database
"""
from typing import Optional


class CharacterSkill:
    """Junction table model for Character-Skill many-to-many relationship"""
    
    TABLE_NAME = "character_skills"
    
    def __init__(
        self,
        character_id: int,
        skill_id: int
    ):
        """
        Initialize CharacterSkill instance
        """
        self.character_id = character_id
        self.skill_id = skill_id
    
    @staticmethod
    def get_create_table_sql() -> str:
        """
        Returns SQL CREATE TABLE statement for character_skills table
        Returns: str - SQL CREATE TABLE statement
        """
        return """
        CREATE TABLE IF NOT EXISTS character_skills (
            character_id INTEGER NOT NULL,
            skill_id INTEGER NOT NULL,
            PRIMARY KEY (character_id, skill_id),
            FOREIGN KEY (character_id) REFERENCES characters(id),
            FOREIGN KEY (skill_id) REFERENCES skills(id)
        )
        """
    
    def to_dict(self) -> dict:
        """
        Convert CharacterSkill instance to dictionary
        Returns: dict - CharacterSkill data as dictionary
        """
        return {
            "character_id": self.character_id,
            "skill_id": self.skill_id
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "CharacterSkill":
        """
        Create CharacterSkill instance from dictionary
        Returns: CharacterSkill - CharacterSkill instance
        """
        return cls(
            character_id=data.get("character_id"),
            skill_id=data.get("skill_id")
        )
