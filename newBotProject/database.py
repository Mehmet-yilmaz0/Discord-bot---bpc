"""
Database connection and setup for SQLite.
Her işlemde bağlantı açılır, işlem bitince kapatılır (taşınabilirlik ve kaynak yönetimi).
Tüm sorgularda parametre kullanımı (?) zorunludur; SQL injection riski parametreli sorgu ile azaltılır.
"""
import sqlite3
from pathlib import Path
from typing import Optional, Tuple, Any
from config import DATABASE_PATH


class _ExecuteResult:
    """execute() sonucu: lastrowid ve rowcount döndürmek için (cursor kapatıldıktan sonra kullanılır)."""
    __slots__ = ("lastrowid", "rowcount")

    def __init__(self, lastrowid: int, rowcount: int):
        self.lastrowid = lastrowid
        self.rowcount = rowcount


class Database:
    """SQLite veritabanı: her işlemde yeni bağlantı açar, iş bitince kapatır."""

    def __init__(self, db_path: Optional[str] = None):
        self.db_path = db_path or DATABASE_PATH
        self._ensure_db_directory()

    def _ensure_db_directory(self):
        """Veritabanı dizinini yoksa oluşturur."""
        db_dir = Path(self.db_path).parent
        db_dir.mkdir(parents=True, exist_ok=True)

    def _new_connection(self) -> sqlite3.Connection:
        """Yeni bir bağlantı açar (sadece dahili kullanım)."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def execute(self, query: str, parameters: Tuple[Any, ...] = ()) -> _ExecuteResult:
        """
        Sorguyu parametrelerle çalıştırır, commit eder, bağlantıyı kapatır.
        SQL injection: Sadece ? placeholder ve parameters tuple kullanın; sorgu metninde kullanıcı girdisi birleştirmeyin.
        Returns: lastrowid ve rowcount içeren sonuç nesnesi.
        """
        conn = self._new_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(query, parameters)
            conn.commit()
            return _ExecuteResult(
                lastrowid=cursor.lastrowid or 0,
                rowcount=cursor.rowcount
            )
        finally:
            conn.close()

    def fetch_one(self, query: str, parameters: Tuple[Any, ...] = ()) -> Optional[sqlite3.Row]:
        """Sorguyu çalıştırır, tek satır döndürür, bağlantıyı kapatır."""
        conn = self._new_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(query, parameters)
            return cursor.fetchone()
        finally:
            conn.close()

    def fetch_all(self, query: str, parameters: Tuple[Any, ...] = ()) -> list:
        """Sorguyu çalıştırır, tüm satırları döndürür, bağlantıyı kapatır."""
        conn = self._new_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(query, parameters)
            return cursor.fetchall()
        finally:
            conn.close()

    def _ensure_characters_columns(self):
        """characters tablosunda class_id yoksa ekler (eski şemalar için)."""
        conn = self._new_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("PRAGMA table_info(characters)")
            rows = cursor.fetchall()
            columns = [row[1] for row in rows]
            if "class_id" not in columns:
                cursor.execute("ALTER TABLE characters ADD COLUMN class_id INTEGER")
            conn.commit()
        finally:
            conn.close()

    def create_tables(self):
        """Tüm tabloları oluşturur."""
        import importlib
        from model.zanaat import Zanaat
        from model.race import Race
        class_module = importlib.import_module('model.class')
        Class = class_module.Class
        from model.skill import Skill
        from model.item import Item
        from model.character import Character
        from model.user import User
        from model.character_skill import CharacterSkill
        from model.class_skill import ClassSkill
        from model.race_skill import RaceSkill
        from model.item_skill import ItemSkill
        from model.character_envanter import CharacterEnvanter

        self.execute(Zanaat.get_create_table_sql())
        self.execute(Race.get_create_table_sql())
        self.execute(Class.get_create_table_sql())
        self.execute(Skill.get_create_table_sql())
        self.execute(Item.get_create_table_sql())
        self.execute(Character.get_create_table_sql())
        self._ensure_characters_columns()
        self.execute(User.get_create_table_sql())
        self.execute(CharacterSkill.get_create_table_sql())
        self.execute(ClassSkill.get_create_table_sql())
        self.execute(RaceSkill.get_create_table_sql())
        self.execute(ItemSkill.get_create_table_sql())
        self.execute(CharacterEnvanter.get_create_table_sql())

    def close(self):
        """Uyumluluk için; artık her işlemde bağlantı kapatıldığı için no-op."""
        pass

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        pass
