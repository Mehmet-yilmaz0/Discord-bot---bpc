"""
ItemSkill junction table model for SQLite database
"""
from typing import Optional


class ItemSkill:
    """Junction table model for Item-Skill many-to-many relationship"""
    
    TABLE_NAME = "item_skills"
    
    def __init__(
        self,
        item_id: int,
        skill_id: int
    ):
        """
        Initialize ItemSkill instance
        """
        self.item_id = item_id
        self.skill_id = skill_id
    
    @staticmethod
    def get_create_table_sql() -> str:
        """
        Returns SQL CREATE TABLE statement for item_skills table
        Returns: str - SQL CREATE TABLE statement
        """
        return """
        CREATE TABLE IF NOT EXISTS item_skills (
            item_id INTEGER NOT NULL,
            skill_id INTEGER NOT NULL,
            PRIMARY KEY (item_id, skill_id),
            FOREIGN KEY (item_id) REFERENCES items(id),
            FOREIGN KEY (skill_id) REFERENCES skills(id)
        )
        """
    
    def to_dict(self) -> dict:
        """
        Convert ItemSkill instance to dictionary
        Returns: dict - ItemSkill data as dictionary
        """
        return {
            "item_id": self.item_id,
            "skill_id": self.skill_id
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "ItemSkill":
        """
        Create ItemSkill instance from dictionary
        Returns: ItemSkill - ItemSkill instance
        """
        return cls(
            item_id=data.get("item_id"),
            skill_id=data.get("skill_id")
        )
