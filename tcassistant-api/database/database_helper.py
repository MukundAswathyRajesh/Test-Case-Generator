import re
import sqlite3
from typing import List, Tuple, Optional, Any

# Mappings of DB tables (DB name, Table Name, Schema (Without id column))
DB_TABLE_MAP = {
    'index': ('Databases/DBIndex.db', 'db_indices', '"chunk_id" INTEGER, "platform_id" INTEGER, "area_id" INTEGER, "source_id" INTEGER'),
    'areas': ('Databases/DBIndex.db', 'areas', '"area_name" TEXT'),
    'sources': ('Databases/DBIndex.db', 'source_types', '"source_name" TEXT, "db_name" TEXT, "table_name" TEXT'),
    'chunks': ('Databases/{0}', '{1}', '"chunk" TEXT'),
    'chunks-staging': ('Databases/{0}', '{1}-staging', '"chunk" TEXT, "platform_id" INTEGER, "area_id" INTEGER, "source_id" INTEGER'),
    'bdd-repos': ('Databases/bddrepos.db', 'bdd_repos', '"repo" TEXT')
}

class DatabaseHelper:
    def __init__(self, db_key: str, db_name: str = "", table_name: str = ""):
        self.db_path, self.table_name = self._get_table_name(db_key, db_name, table_name)
        self._create_table(schema=DB_TABLE_MAP[db_key][2])
        self.columns = re.findall(r'["\'](\w+)["\']', DB_TABLE_MAP[db_key][2])
        self.columns=[column.strip("\"\'") for column in self.columns]
        # self._create_column_index()

    def _get_table_name(self, db_key: str, db_name: str = "", chunk_table_name: str = "") -> Tuple[str, str]:
        db_path = DB_TABLE_MAP[db_key][0]
        table_name = DB_TABLE_MAP[db_key][1]
        if db_key in ('chunks', 'chunks-staging'):
            db_path = db_path.format(db_name, chunk_table_name)
            table_name = table_name.format(db_name, chunk_table_name)
        return db_path, table_name

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path)

    def _create_table(self, schema: str) -> None:
        with self._connect() as conn:
            conn.execute(f'CREATE TABLE IF NOT EXISTS "{self.table_name}" ("id" INTEGER PRIMARY KEY, {schema})')

    # def _create_column_index(self) -> None:
    #     if not self.indexed_column_name:
    #         return
    #     with self._connect() as conn:
    #         conn.execute(f'CREATE INDEX IF NOT EXISTS {self.indexed_column_name}_index ON {self.table_name}({self.indexed_column_name} COLLATE NOCASE)')

    def _create_row_dict(self, row_tuple: Tuple[Any, ...], columns: List[str] = [], with_id: bool = False) -> dict:
        if not columns:
            columns = list(self.columns)
            if with_id:
                columns.insert(0, "id")
        assert len(row_tuple) == len(columns), f"Expected {len(columns)} params in the Tuple"
        return dict(zip(columns, row_tuple))

    def _split_column_str(self, columns_str: str) -> List[str]:
        if columns_str.strip() == '*':
            return []
        columns = [column.strip().lower() for column in columns_str.split(',')]
        for column in columns:
            assert column=='id' or column in self.columns, f"Column name '{column}' not present in the table"
        return columns

    def insert_custom(self, columns: List[str], values: Tuple[Any, ...]) -> int:
        placeholders = ', '.join(['?'] * len(values))
        column_str = ', '.join(columns)
        query = f'INSERT INTO "{self.table_name}" ({column_str}) VALUES ({placeholders})'
        try:
            with self._connect() as conn:
                cursor = conn.cursor()
                cursor.execute(query, values)
                conn.commit()
                return cursor.lastrowid
        except Exception as e:
            print(f"Insert failed: {e}")
            return -1

    def insert_row_with_id(self, values: Tuple[Any, ...]) -> int:
        assert len(values) == len(self.columns), f"Expected {len(self.columns)} values for the column"
        placeholders = ', '.join(['?'] * len(values))
        query = f'INSERT INTO "{self.table_name}" ({", ".join(self.columns)}) VALUES ({placeholders})'
        try:
            with self._connect() as conn:
                cursor = conn.cursor()
                cursor.execute(query, values)
                conn.commit()
                return cursor.lastrowid
        except Exception as e:
            print(f"Insert failed: {e}")
            return -1

    def fetch_by_filter(self, columns_str: str = '*', where_clause: str = '', params: Tuple[Any, ...] = ()) -> Optional[List[dict]]:
        columns = self._split_column_str(columns_str)
        query = f'SELECT {columns_str} FROM "{self.table_name}"'
        if where_clause:
            query += f' WHERE {where_clause}'
        try:
            with self._connect() as conn:
                cursor = conn.cursor()
                cursor.execute(query, params)
                return [self._create_row_dict(row, columns=columns, with_id=(columns_str == '*')) for row in cursor.fetchall()]
        except Exception as e:
            print(f"Fetch failed: {e}")
            return None

    def fetch_by_id(self, row_id: int, columns_str: str = '*') -> Optional[dict]:
        columns = self._split_column_str(columns_str)
        query = f'SELECT {columns_str} FROM "{self.table_name}" WHERE id = ?'
        try:
            with self._connect() as conn:
                cursor = conn.cursor()
                cursor.execute(query, (row_id,))
                result = cursor.fetchone()
                return self._create_row_dict(result, columns,with_id=(columns_str == '*')) if result else None
        except Exception as e:
            print(f"Fetch by ID failed: {e}")
            return None

    # def fetch_id_by_indexed_column(self, column_value: str) -> Optional[int]:
    #     query = f'SELECT id FROM "{self.table_name}" WHERE {self.indexed_column_name} = ?'
    #     try:
    #         with self._connect() as conn:
    #             cursor = conn.cursor()
    #             cursor.execute(query, (column_value,))
    #             result = cursor.fetchone()
    #             return result[0] if result else None
    #     except Exception as e:
    #         print(f"Fetch ID by indexed column failed: {e}")
    #         return None

    def fetch_all(self) -> List[dict]:
        query = f'SELECT * FROM "{self.table_name}"'
        try:
            with self._connect() as conn:
                cursor = conn.cursor()
                cursor.execute(query)
                return [self._create_row_dict(row, with_id=True) for row in cursor.fetchall()]
        except Exception as e:
            print(f"Fetch all failed: {e}")
            return []

    def delete(self, where_clause: str = '', params: Tuple[Any, ...] = ()) -> bool:
        query = f'DELETE FROM "{self.table_name}"'
        if where_clause:
            query += f' WHERE {where_clause}'
        try:
            with self._connect() as conn:
                conn.execute(query, params)
            return True
        except Exception as e:
            print(f"Delete failed: {e}")
            return False

    def replace_table_data(self, from_table_key: str, db_name: str = "", table_name: str = "") -> None:
        self.delete()
        from_db_path, from_table_name = self._get_table_name(from_table_key, db_name, table_name)
        insert_query = f"INSERT INTO {self.table_name} SELECT {','.join(self.columns)} FROM {from_table_name}"
        drop_query = f"DROP TABLE {from_table_name}"
        try:
            with self._connect() as conn:
                cursor = conn.cursor()
                cursor.execute(insert_query)
                cursor.execute(drop_query)
        except Exception as e:
            print(f"Replace table data failed: {e}")