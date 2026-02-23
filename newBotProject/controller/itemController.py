"""
Item Controller
"""
from typing import Optional
from database import Database
from model.item import Item


class ItemController:
    """Controller for Item model operations"""
    
    def __init__(self, db: Database):
        """
        Initialize ItemController with database instance
        """
        self.db = db
    
    def get_item_id_by_name(self, item_name: str) -> Optional[int]:
        """
        Get item ID by name (case-insensitive)
        Returns: Optional[int] - Item ID or None if not found
        """
        query = "SELECT id FROM items WHERE LOWER(name) = LOWER(?)"
        row = self.db.fetch_one(query, (item_name,))
        if row:
            return row["id"]
        return None
    
    def get_item_by_id(self, item_id: int) -> Optional[Item]:
        """
        Get item by ID
        Returns: Optional[Item] - Item instance or None if not found
        """
        query = "SELECT * FROM items WHERE id = ?"
        row = self.db.fetch_one(query, (item_id,))
        if row:
            return Item.from_dict(dict(row))
        return None
    
    def create_item(self, item_data: dict) -> Optional[Item]:
        """
        Create a new item
        Returns: Optional[Item] - Created Item instance or None if failed
        """
        query = "INSERT INTO items (name, description) VALUES (?, ?)"
        try:
            cursor = self.db.execute(
                query,
                (
                    item_data.get("name", ""),
                    item_data.get("description", "")
                )
            )
            item_id = cursor.lastrowid
            result = self.get_item_by_id(item_id)
            return result
        except Exception as e:
            print(f"Error creating item: {e}")
            return None
    
    def delete_item(self, item_id: int) -> bool:
        """
        Delete an item by ID
        Returns: bool - True if deleted, False otherwise
        """
        query = "DELETE FROM items WHERE id = ?"
        try:
            self.db.execute(query, (item_id,))
            return True
        except Exception as e:
            print(f"Error deleting item: {e}")
            return False
    
    def remove_skill_from_item(self, item_id: int, skill_id: int) -> bool:
        """
        Remove a skill from an item (delete from item_skills junction table).
        Returns: bool - True if removed, False otherwise
        """
        query = "DELETE FROM item_skills WHERE item_id = ? AND skill_id = ?"
        try:
            self.db.execute(query, (item_id, skill_id))
            return True
        except Exception as e:
            print(f"Error removing skill from item: {e}")
            return False
    
    def get_all_items(self) -> list:
        """
        Get all items with id and name
        Returns: list - List of dicts with 'id' and 'name' keys
        """
        query = "SELECT id, name FROM items ORDER BY id"
        rows = self.db.fetch_all(query)
        return [{"id": row["id"], "name": row["name"]} for row in rows]