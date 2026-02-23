"""
ClassSkill junction table model for SQLite database
"""
from typing import Optional


class ClassSkill:
    """Junction table model for Class-Skill many-to-many relationship"""
    
    TABLE_NAME = "class_skills"
    
    def __init__(
        self,
        class_id: int,
        skill_id: int,
        blocked_skill_id: Optional[int] = None
    ):
        """
        Initialize ClassSkill instance
        """
        self.class_id = class_id
        self.skill_id = skill_id
        self.blocked_skill_id = blocked_skill_id
    
    @staticmethod
    def get_create_table_sql() -> str:
        """
        Returns SQL CREATE TABLE statement for class_skills table
        Returns: str - SQL CREATE TABLE statement
        """
        return """
        CREATE TABLE IF NOT EXISTS class_skills (
            class_id INTEGER NOT NULL,
            skill_id INTEGER NOT NULL,
            blocked_skill_id INTEGER,
            PRIMARY KEY (class_id, skill_id),
            FOREIGN KEY (class_id) REFERENCES classes(id),
            FOREIGN KEY (skill_id) REFERENCES skills(id),
            FOREIGN KEY (blocked_skill_id) REFERENCES skills(id)
        )
        """
    
    def to_dict(self) -> dict:
        """
        Convert ClassSkill instance to dictionary
        Returns: dict - ClassSkill data as dictionary
        """
        return {
            "class_id": self.class_id,
            "skill_id": self.skill_id,
            "blocked_skill_id": self.blocked_skill_id
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "ClassSkill":
        """
        Create ClassSkill instance from dictionary
        Returns: ClassSkill - ClassSkill instance
        """
        return cls(
            class_id=data.get("class_id"),
            skill_id=data.get("skill_id"),
            blocked_skill_id=data.get("blocked_skill_id")
        )
