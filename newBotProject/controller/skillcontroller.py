"""
Skill Controller
"""
from typing import Optional
from database import Database
from model.skill import Skill


class SkillController:
    """Controller for Skill model operations"""
    
    def __init__(self, db: Database):
        """
        Initialize SkillController with database instance
        """
        self.db = db
    
    def get_skill_id_by_name(self, skill_name: str) -> Optional[int]:
        """
        Get skill ID by name (case-insensitive)
        Returns: Optional[int] - Skill ID or None if not found
        """
        query = "SELECT id FROM skills WHERE LOWER(name) = LOWER(?)"
        row = self.db.fetch_one(query, (skill_name,))
        if row:
            return row["id"]
        return None
    
    def get_skill_by_id(self, skill_id: int) -> Optional[Skill]:
        """
        Get skill by ID
        Returns: Optional[Skill] - Skill instance or None if not found
        """
        query = "SELECT * FROM skills WHERE id = ?"
        row = self.db.fetch_one(query, (skill_id,))
        if row:
            return Skill.from_dict(dict(row))
        return None
    
    def create_skill(self, skill_data: dict) -> Optional[Skill]:
        """
        Create a new skill
        Returns: Optional[Skill] - Created Skill instance or None if failed
        """
        query = """
        INSERT INTO skills (name, description, min_version, max_version, xp)
        VALUES (?, ?, ?, ?, ?)
        """
        try:
            cursor = self.db.execute(
                query,
                (
                    skill_data.get("name", ""),
                    skill_data.get("description", ""),
                    skill_data.get("min_version", ""),
                    skill_data.get("max_version", ""),
                    skill_data.get("xp", 0)
                )
            )
            skill_id = cursor.lastrowid
            return self.get_skill_by_id(skill_id)
        except Exception as e:
            print(f"Error creating skill: {e}")
            return None
    
    def delete_skill(self, skill_id: int) -> bool:
        """
        Delete a skill by ID
        Returns: bool - True if deleted, False otherwise
        """
        query = "DELETE FROM skills WHERE id = ?"
        try:
            self.db.execute(query, (skill_id,))
            return True
        except Exception as e:
            print(f"Error deleting skill: {e}")
            return False
    
    def get_all_skills(self) -> list:
        """
        Get all skills with id and name
        Returns: list - List of dicts with 'id' and 'name' keys
        """
        query = "SELECT id, name FROM skills ORDER BY id"
        rows = self.db.fetch_all(query)
        return [{"id": row["id"], "name": row["name"]} for row in rows]