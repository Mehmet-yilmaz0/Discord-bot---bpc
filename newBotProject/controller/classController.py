"""
Class Controller
"""
from typing import Optional
from database import Database
import importlib

# Import Class model using importlib because 'class' is a Python keyword
class_module = importlib.import_module('model.class')
Class = class_module.Class


class ClassController:
    """Controller for Class model operations"""
    
    def __init__(self, db: Database):
        """
        Initialize ClassController with database instance
        """
        self.db = db
    
    def get_class_id_by_name(self, class_name: str) -> Optional[int]:
        """
        Get class ID by name (case-insensitive)
        Returns: Optional[int] - Class ID or None if not found
        """
        query = "SELECT id FROM classes WHERE LOWER(name) = LOWER(?)"
        row = self.db.fetch_one(query, (class_name,))
        if row:
            return row["id"]
        return None
    
    def get_class_by_id(self, class_id: int) -> Optional[Class]:
        """
        Get class by ID
        Returns: Optional[Class] - Class instance or None if not found
        """
        query = "SELECT * FROM classes WHERE id = ?"
        row = self.db.fetch_one(query, (class_id,))
        if row:
            return Class.from_dict(dict(row))
        return None
    
    def create_class(self, class_data: dict) -> Optional[Class]:
        """
        Create a new class
        Returns: Optional[Class] - Created Class instance or None if failed
        """
        query = "INSERT INTO classes (name, description) VALUES (?, ?)"
        try:
            cursor = self.db.execute(
                query,
                (
                    class_data.get("name", ""),
                    class_data.get("description", "")
                )
            )
            class_id = cursor.lastrowid
            return self.get_class_by_id(class_id)
        except Exception as e:
            print(f"Error creating class: {e}")
            return None
    
    def delete_class(self, class_id: int) -> bool:
        """
        Delete a class by ID
        Returns: bool - True if deleted, False otherwise
        """
        query = "DELETE FROM classes WHERE id = ?"
        try:
            self.db.execute(query, (class_id,))
            return True
        except Exception as e:
            print(f"Error deleting class: {e}")
            return False
    
    def remove_skill_from_class(self, class_id: int, skill_id: int) -> bool:
        """
        Remove a skill from a class (delete from class_skills junction table).
        Returns: bool - True if removed, False otherwise
        """
        query = "DELETE FROM class_skills WHERE class_id = ? AND skill_id = ?"
        try:
            self.db.execute(query, (class_id, skill_id))
            return True
        except Exception as e:
            print(f"Error removing skill from class: {e}")
            return False
    
    def get_all_classes(self) -> list:
        """
        Get all classes with id and name
        Returns: list - List of dicts with 'id' and 'name' keys
        """
        query = "SELECT id, name FROM classes ORDER BY id"
        rows = self.db.fetch_all(query)
        return [{"id": row["id"], "name": row["name"]} for row in rows]