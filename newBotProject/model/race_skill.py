"""
RaceSkill junction table model for SQLite database
"""
from typing import Optional


class RaceSkill:
    """Junction table model for Race-Skill many-to-many relationship"""
    
    TABLE_NAME = "race_skills"
    
    def __init__(
        self,
        race_id: int,
        skill_id: int,
        blocked_skill_id: Optional[int] = None
    ):
        """
        Initialize RaceSkill instance
        """
        self.race_id = race_id
        self.skill_id = skill_id
        self.blocked_skill_id = blocked_skill_id
    
    @staticmethod
    def get_create_table_sql() -> str:
        """
        Returns SQL CREATE TABLE statement for race_skills table
        Returns: str - SQL CREATE TABLE statement
        """
        return """
        CREATE TABLE IF NOT EXISTS race_skills (
            race_id INTEGER NOT NULL,
            skill_id INTEGER NOT NULL,
            blocked_skill_id INTEGER,
            PRIMARY KEY (race_id, skill_id),
            FOREIGN KEY (race_id) REFERENCES races(id),
            FOREIGN KEY (skill_id) REFERENCES skills(id),
            FOREIGN KEY (blocked_skill_id) REFERENCES skills(id)
        )
        """
    
    def to_dict(self) -> dict:
        """
        Convert RaceSkill instance to dictionary
        Returns: dict - RaceSkill data as dictionary
        """
        return {
            "race_id": self.race_id,
            "skill_id": self.skill_id,
            "blocked_skill_id": self.blocked_skill_id
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "RaceSkill":
        """
        Create RaceSkill instance from dictionary
        Returns: RaceSkill - RaceSkill instance
        """
        return cls(
            race_id=data.get("race_id"),
            skill_id=data.get("skill_id"),
            blocked_skill_id=data.get("blocked_skill_id")
        )
