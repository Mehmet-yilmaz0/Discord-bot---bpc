"""
Character envanter (inventory) model for SQLite database
"""
from typing import Optional


class CharacterEnvanter:
    """Model for character inventory: character_id + item_id + quantity"""

    TABLE_NAME = "character_envanter"

    def __init__(
        self,
        character_id: int = 0,
        item_id: int = 0,
        quantity: int = 1
    ):
        self.character_id = character_id
        self.item_id = item_id
        self.quantity = quantity

    @staticmethod
    def get_create_table_sql() -> str:
        return """
        CREATE TABLE IF NOT EXISTS character_envanter (
            character_id INTEGER NOT NULL,
            item_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL DEFAULT 1,
            PRIMARY KEY (character_id, item_id),
            FOREIGN KEY (character_id) REFERENCES characters(id),
            FOREIGN KEY (item_id) REFERENCES items(id)
        )
        """

    def to_dict(self) -> dict:
        return {
            "character_id": self.character_id,
            "item_id": self.item_id,
            "quantity": self.quantity
        }

    @classmethod
    def from_dict(cls, data: dict) -> "CharacterEnvanter":
        return cls(
            character_id=data.get("character_id", 0),
            item_id=data.get("item_id", 0),
            quantity=data.get("quantity", 1)
        )
