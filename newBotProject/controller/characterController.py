"""
Character Controller
"""
from typing import Optional, Dict
from database import Database
from model.character import Character


class CharacterController:
    """Controller for Character model operations"""
    
    def __init__(self, db: Database):
        """
        Initialize CharacterController with database instance
        """
        self.db = db
    
    def create_character(self, character_data: Dict) -> Character:
        """
        Create a new character and save to database
        character_data: {"name": str, "race_id": int, "zanaat_id": Optional[int], "character_description": str, "güc": int, "hız": int, "dayanıklılık": int, "mana_deposu": int, "zeka": int, "büyü_gücü": int, "şans": int, "total_xp": Optional[int]}
        Returns: Character - Created character instance
        """
        query = """
        INSERT INTO characters (name, race_id, zanaat_id, class_id, character_description, güc, hız, dayanıklılık, mana_deposu, zeka, büyü_gücü, şans, current_xp, total_xp)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        parameters = (
            character_data["name"],
            character_data["race_id"],
            character_data.get("zanaat_id"),
            character_data.get("class_id"),
            character_data["character_description"],
            character_data["güc"],
            character_data["hız"],
            character_data["dayanıklılık"],
            character_data["mana_deposu"],
            character_data["zeka"],
            character_data["büyü_gücü"],
            character_data["şans"],
            character_data.get("current_xp", 0),
            character_data.get("total_xp", 0)
        )
        cursor = self.db.execute(query, parameters)
        character_id = cursor.lastrowid
        
        # Fetch the created character
        fetch_query = "SELECT * FROM characters WHERE id = ?"
        row = self.db.fetch_one(fetch_query, (character_id,))
        if row:
            return Character.from_dict(dict(row))
        raise Exception("Failed to retrieve created character")
    
    def get_character_by_id(self, character_id: int) -> Optional[Character]:
        """
        Get character by ID
        Returns: Optional[Character] - Character instance or None if not found
        """
        query = "SELECT * FROM characters WHERE id = ?"
        row = self.db.fetch_one(query, (character_id,))
        if row:
            return Character.from_dict(dict(row))
        return None
    
    def get_all_characters(self) -> list:
        """
        Get all characters with id, name, and total_xp, ordered by total_xp descending
        Returns: list - List of dicts with 'id', 'name', and 'total_xp' keys
        """
        query = "SELECT id, name, total_xp FROM characters ORDER BY total_xp DESC"
        rows = self.db.fetch_all(query)
        return [{"id": row["id"], "name": row["name"], "total_xp": row["total_xp"]} for row in rows]
    
    def get_character_by_name(self, name: str) -> Optional[Character]:
        """
        Get character by name (case-insensitive)
        Returns: Optional[Character] - Character instance or None if not found
        """
        query = "SELECT * FROM characters WHERE LOWER(name) = LOWER(?)"
        row = self.db.fetch_one(query, (name,))
        if row:
            return Character.from_dict(dict(row))
        return None
    
    def update_character_stat(self, character_id: int, stat_name: str, amount: int) -> bool:
        """
        Update a character's stat by adding the specified amount (negative = geri al).
        Sonuç 0'ın altına düşmez. stat_name: güc, hız, dayanıklılık, mana_deposu, zeka, büyü_gücü, şans
        Returns: bool - True if successful, False otherwise
        """
        valid_stats = ['güc', 'hız', 'dayanıklılık', 'mana_deposu', 'zeka', 'büyü_gücü', 'şans']
        if stat_name not in valid_stats:
            return False
        # MAX(0, ...) ile 0'ın altına düşmesini engelle
        query = f"UPDATE characters SET {stat_name} = MAX(0, {stat_name} + ?) WHERE id = ?"
        try:
            self.db.execute(query, (amount, character_id))
            return True
        except Exception:
            return False

    def update_character_xp(self, character_id: int, amount: int) -> bool:
        """
        Update a character's current_xp and total_xp by adding the specified amount (negative = geri al).
        Sonuç 0'ın altına düşmez.
        Returns: bool - True if successful, False otherwise
        """
        query = "UPDATE characters SET current_xp = MAX(0, current_xp + ?), total_xp = MAX(0, total_xp + ?) WHERE id = ?"
        try:
            self.db.execute(query, (amount, amount, character_id))
            return True
        except Exception:
            return False
    
    def add_skill_to_character(self, character_id: int, skill_id: int) -> bool:
        """
        Add a skill to a character (insert into character_skills junction table).
        Returns: bool - True if added, False on duplicate or error
        """
        query = "INSERT INTO character_skills (character_id, skill_id) VALUES (?, ?)"
        try:
            self.db.execute(query, (character_id, skill_id))
            return True
        except Exception:
            return False
    
    def remove_skill_from_character(self, character_id: int, skill_id: int) -> bool:
        """
        Remove a skill from a character (delete from character_skills junction table).
        Returns: bool - True if removed, False otherwise
        """
        query = "DELETE FROM character_skills WHERE character_id = ? AND skill_id = ?"
        try:
            self.db.execute(query, (character_id, skill_id))
            return True
        except Exception:
            return False