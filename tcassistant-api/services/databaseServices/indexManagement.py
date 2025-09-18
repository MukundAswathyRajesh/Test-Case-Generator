from database.database_helper import DatabaseHelper

class IndexDBManagement:
    def __init__(self):
        self.database_helper = DatabaseHelper('index')

    def add_index(self, chunk_id: int, platform_id: int, area_id: int, source_id: int) -> int:
        return self.database_helper.insert_row_with_id((chunk_id, platform_id, area_id, source_id))

    def get_ids_by_source(self, source_id: int) -> list[int]:
        rows = self.database_helper.fetch_by_filter(
            columns_str='id',
            where_clause="source_id=?",
            params=(source_id,)
        )
        if not rows:
            return []
        return [row["id"] for row in rows]

    def delete_ids_by_source(self, source_id: int) -> bool:
        return self.database_helper.delete(
            where_clause='source_id=?',
            params=(source_id,)
        )
