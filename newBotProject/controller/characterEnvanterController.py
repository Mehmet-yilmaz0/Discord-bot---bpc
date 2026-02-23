"""
Character Envanter (Inventory) Controller
"""
from typing import List
from database import Database


class CharacterEnvanterController:
    """Controller for character_envanter (inventory) operations"""

    def __init__(self, db: Database):
        self.db = db

    def get_inventory_by_character_id(self, character_id: int) -> List[dict]:
        """
        Get inventory rows for a character: list of {item_id, quantity}.
        Returns: list of dicts with keys item_id, quantity
        """
        query = """
        SELECT item_id, quantity FROM character_envanter
        WHERE character_id = ?
        ORDER BY item_id
        """
        rows = self.db.fetch_all(query, (character_id,))
        return [{"item_id": row["item_id"], "quantity": row["quantity"]} for row in rows]

    def use_item(self, character_id: int, item_id: int) -> bool:
        """
        Consume one of the item from character's inventory.
        If quantity is 1, removes the row; otherwise decrements quantity.
        Returns: True if item was found and used, False if not in inventory or quantity 0
        """
        query = "SELECT quantity FROM character_envanter WHERE character_id = ? AND item_id = ?"
        row = self.db.fetch_one(query, (character_id, item_id))
        if not row or row["quantity"] < 1:
            return False
        qty = row["quantity"]
        if qty == 1:
            self.db.execute(
                "DELETE FROM character_envanter WHERE character_id = ? AND item_id = ?",
                (character_id, item_id)
            )
        else:
            self.db.execute(
                "UPDATE character_envanter SET quantity = quantity - 1 WHERE character_id = ? AND item_id = ?",
                (character_id, item_id)
            )
        return True

    def add_item(self, character_id: int, item_id: int, quantity: int = 1) -> bool:
        """
        Add item(s) to character's inventory. If row exists, increments quantity; else inserts new row.
        Returns: True on success
        """
        if quantity < 1:
            return False
        query = "SELECT quantity FROM character_envanter WHERE character_id = ? AND item_id = ?"
        row = self.db.fetch_one(query, (character_id, item_id))
        if row:
            self.db.execute(
                "UPDATE character_envanter SET quantity = quantity + ? WHERE character_id = ? AND item_id = ?",
                (quantity, character_id, item_id)
            )
        else:
            self.db.execute(
                "INSERT INTO character_envanter (character_id, item_id, quantity) VALUES (?, ?, ?)",
                (character_id, item_id, quantity)
            )
        return True

    def remove_item(self, character_id: int, item_id: int, amount: int = 1) -> bool:
        """
        Remove amount of item from character's inventory (admin use). If quantity <= amount, deletes row; else decrements.
        Returns: True if item was present and removed, False if not in inventory or insufficient quantity
        """
        if amount < 1:
            return False
        query = "SELECT quantity FROM character_envanter WHERE character_id = ? AND item_id = ?"
        row = self.db.fetch_one(query, (character_id, item_id))
        if not row or row["quantity"] < amount:
            return False
        qty = row["quantity"]
        if qty <= amount:
            self.db.execute(
                "DELETE FROM character_envanter WHERE character_id = ? AND item_id = ?",
                (character_id, item_id)
            )
        else:
            self.db.execute(
                "UPDATE character_envanter SET quantity = quantity - ? WHERE character_id = ? AND item_id = ?",
                (amount, character_id, item_id)
            )
        return True
