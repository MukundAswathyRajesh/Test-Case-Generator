from database.database_helper import DatabaseHelper

class ChunkDBManagement:
    CHUNKS_TABLE = 'chunks'
    STAGING_TABLE = 'chunks-staging'
    SOURCES_TABLE = 'sources'

    def getSourceTable(self, sourceId: int) -> tuple[str, str]:
        databaseHelper = DatabaseHelper(self.SOURCES_TABLE)
        tableDetails = databaseHelper.fetch_by_id(sourceId, columns_str='db_name,table_name')
        if not tableDetails:
            raise ValueError(f"Source ID {sourceId} not found in sources table.")
        return tableDetails["db_name"], tableDetails["table_name"]

    def addChunk(self, chunk: str, sourceId: int) -> int:
        dbName, tableName = self.getSourceTable(sourceId)
        databaseHelper = DatabaseHelper(self.CHUNKS_TABLE, db_name=dbName, table_name=tableName)
        return databaseHelper.insert_row_with_id((chunk,))

    def getChunkById(self, id: int, sourceId: int) -> str | None:
        dbName, tableName = self.getSourceTable(sourceId)
        databaseHelper = DatabaseHelper(self.CHUNKS_TABLE, db_name=dbName, table_name=tableName)
        result = databaseHelper.fetch_by_id(id)
        return result.get("chunk") if result else None

    def clearTable(self, sourceId: int) -> bool:
        dbName, tableName = self.getSourceTable(sourceId)
        databaseHelper = DatabaseHelper(self.CHUNKS_TABLE, db_name=dbName, table_name=tableName)
        return databaseHelper.delete()

    def prepareStagingTable(self, sourceId: int) -> None:
        dbName, tableName = self.getSourceTable(sourceId)
        databaseHelperStaging = DatabaseHelper(self.STAGING_TABLE, db_name=dbName, table_name=tableName)
        databaseHelperStaging.delete()

    def addToStaging(self, chunk: str,areaId:int,platformid:int, sourceId: int) -> int:
        dbName, tableName = self.getSourceTable(sourceId)
        databaseHelper = DatabaseHelper(self.STAGING_TABLE, db_name=dbName, table_name=tableName)
        return databaseHelper.insert_row_with_id((chunk,platformid,areaId,sourceId))

    def finalizeUpdate(self, sourceId: int) -> None:
        dbName, tableName = self.getSourceTable(sourceId)
        databaseHelper = DatabaseHelper(self.CHUNKS_TABLE, db_name=dbName, table_name=tableName)
        databaseHelper.replace_table_data(self.STAGING_TABLE, db_name=dbName, table_name=tableName)
