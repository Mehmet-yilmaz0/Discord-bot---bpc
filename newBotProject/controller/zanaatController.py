"""
Zanaat Controller
"""
from typing import Optional
from database import Database
from model.zanaat import Zanaat


class ZanaatController:
    """Controller for Zanaat model operations"""
    
    def __init__(self, db: Database):
        """
        Initialize ZanaatController with database instance
        """
        self.db = db
    
    def get_zanaat_id_by_name(self, zanaat_name: str) -> Optional[int]:
        """
        Get zanaat ID by name (case-insensitive)
        Returns: Optional[int] - Zanaat ID or None if not found
        """
        query = "SELECT id FROM zanaatlar WHERE LOWER(name) = LOWER(?)"
        row = self.db.fetch_one(query, (zanaat_name,))
        if row:
            return row["id"]
        return None

    def get_zanaat_by_id(self, zanaat_id: int):
        """
        Get zanaat by ID
        Returns: Optional[Zanaat] - Zanaat instance or None if not found
        """
        from model.zanaat import Zanaat
        query = "SELECT * FROM zanaatlar WHERE id = ?"
        row = self.db.fetch_one(query, (zanaat_id,))
        if row:
            return Zanaat.from_dict(dict(row))
        return None
    
    def create_zanaat(self, zanaat_data: dict):
        """
        Create a new zanaat
        Returns: Optional[Zanaat] - Created Zanaat instance or None if failed
        """
        from model.zanaat import Zanaat
        query = "INSERT INTO zanaatlar (name) VALUES (?)"
        try:
            cursor = self.db.execute(query, (zanaat_data.get("name", ""),))
            zanaat_id = cursor.lastrowid
            return self.get_zanaat_by_id(zanaat_id)
        except Exception as e:
            print(f"Error creating zanaat: {e}")
            return None
    
    def delete_zanaat(self, zanaat_id: int) -> bool:
        """
        Delete a zanaat by ID
        Returns: bool - True if deleted, False otherwise
        """
        query = "DELETE FROM zanaatlar WHERE id = ?"
        try:
            self.db.execute(query, (zanaat_id,))
            return True
        except Exception as e:
            print(f"Error deleting zanaat: {e}")
            return False
    
    def get_all_zanaatlar(self) -> list:
        """
        Get all zanaatlar with id and name
        Returns: list - List of dicts with 'id' and 'name' keys
        """
        query = "SELECT id, name FROM zanaatlar ORDER BY id"
        rows = self.db.fetch_all(query)
        return [{"id": row["id"], "name": row["name"]} for row in rows]