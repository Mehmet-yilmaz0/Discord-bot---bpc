"""
Race Controller
"""
from typing import Optional
from database import Database
from model.race import Race


class RaceController:
    """Controller for Race model operations"""
    
    def __init__(self, db: Database):
        """
        Initialize RaceController with database instance
        """
        self.db = db
    
    def get_race_id_by_name(self, race_name: str) -> Optional[int]:
        """
        Get race ID by name (case-insensitive)
        Returns: Optional[int] - Race ID or None if not found
        """
        query = "SELECT id FROM races WHERE LOWER(name) = LOWER(?)"
        row = self.db.fetch_one(query, (race_name,))
        if row:
            return row["id"]
        return None
    
    def get_race_by_id(self, race_id: int) -> Optional[Race]:
        """
        Get race by ID
        Returns: Optional[Race] - Race instance or None if not found
        """
        query = "SELECT * FROM races WHERE id = ?"
        row = self.db.fetch_one(query, (race_id,))
        if row:
            return Race.from_dict(dict(row))
        return None
    
    def create_race(self, race_data: dict) -> Optional[Race]:
        """
        Create a new race
        Returns: Optional[Race] - Created Race instance or None if failed
        """
        query = """
        INSERT INTO races (name, description, base_güc, base_hız, base_dayanıklılık, 
                          base_mana_deposu, base_zeka, base_büyü_gücü, base_şans)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        try:
            cursor = self.db.execute(
                query,
                (
                    race_data.get("name", ""),
                    race_data.get("description", ""),
                    race_data.get("base_güc", 0),
                    race_data.get("base_hız", 0),
                    race_data.get("base_dayanıklılık", 0),
                    race_data.get("base_mana_deposu", 0),
                    race_data.get("base_zeka", 5),
                    race_data.get("base_büyü_gücü", 5),
                    race_data.get("base_şans", 5)
                )
            )
            race_id = cursor.lastrowid
            return self.get_race_by_id(race_id)
        except Exception as e:
            print(f"Error creating race: {e}")
            return None
    
    def delete_race(self, race_id: int) -> bool:
        """
        Delete a race by ID
        Returns: bool - True if deleted, False otherwise
        """
        query = "DELETE FROM races WHERE id = ?"
        try:
            self.db.execute(query, (race_id,))
            return True
        except Exception as e:
            print(f"Error deleting race: {e}")
            return False
    
    def add_skill_to_race(self, race_id: int, skill_id: int, blocked_skill_id: Optional[int] = None) -> bool:
        """
        Add a skill to a race
        Returns: bool - True if added, False otherwise
        """
        query = """
        INSERT INTO race_skills (race_id, skill_id, blocked_skill_id)
        VALUES (?, ?, ?)
        """
        try:
            self.db.execute(query, (race_id, skill_id, blocked_skill_id))
            return True
        except Exception as e:
            print(f"Error adding skill to race: {e}")
            return False
    
    def remove_skill_from_race(self, race_id: int, skill_id: int) -> bool:
        """
        Remove a skill from a race
        Returns: bool - True if removed, False otherwise
        """
        query = "DELETE FROM race_skills WHERE race_id = ? AND skill_id = ?"
        try:
            self.db.execute(query, (race_id, skill_id))
            return True
        except Exception as e:
            print(f"Error removing skill from race: {e}")
            return False
    
    def get_all_races(self) -> list:
        """
        Get all races with id and name
        Returns: list - List of dicts with 'id' and 'name' keys
        """
        query = "SELECT id, name FROM races ORDER BY id"
        rows = self.db.fetch_all(query)
        return [{"id": row["id"], "name": row["name"]} for row in rows]