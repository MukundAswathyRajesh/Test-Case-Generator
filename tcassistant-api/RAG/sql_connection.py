import sqlite3


tableNameMap={
    'helpPage':'chunks',
    'bdd':'scenarios',
    'bdd-repos':'repos'
}

class SQLConnection:
    dbNameMap= {'helpPage':'RAGchunkstore.db','bdd':'BDDRAGchunkstore.db',
    'bdd-repos':'BDDRAGchunkstore.db'}
    tableName='chunks'
    dbname='RAGchunkstore.db'
    contentColumn='content'
    idColumn='id'

    def __init__(self,tableType):        
        self.tableName=tableNameMap.get(tableType,'chunks')
        self.dbname=self.dbNameMap.get(tableType,'RAGchunkstore.db')
        with sqlite3.connect(self.dbname) as connection:
            cursor = connection.cursor()
            cursor.execute(f'CREATE TABLE IF NOT EXISTS "{self.tableName}" ("{self.contentColumn}" TEXT)')
            connection.commit()

    def addText(self,text):        
        text=self.removeQuotes(text)
        with sqlite3.connect(self.dbname) as connection:
            cursor = connection.cursor()
            cursor.execute(f'INSERT INTO "{self.tableName}" VALUES (\'{text}\')')
            connection.commit()
            return cursor.lastrowid
        return -1
    
    def getText(self,id):        
        with sqlite3.connect(self.dbname) as connection:
            cursor = connection.cursor()
            cursor.execute(f'SELECT "{self.contentColumn}" FROM {self.tableName} WHERE rowid={id}')
            result=cursor.fetchone()
            if(result and len(result)>0):
                return self.addQuotes(result[0])
        return ""

    def getAll(self):
        with sqlite3.connect(self.dbname) as connection:
            cursor = connection.cursor()
            cursor.execute(f'SELECT "{self.contentColumn}" FROM {self.tableName}')
            results=cursor.fetchall()
            if(results and len(results)>0):
                results=[self.addQuotes(result) for result in results]
        return []
    
    def removeAll(self):
        with sqlite3.connect(self.dbname) as connection:
            cursor = connection.cursor()
            cursor.execute(f'DELETE FROM "{self.tableName}"')            
            connection.commit()
        return True
    
    def removeQuotes(self,text):
        return text.replace('\'','\'\'')
    def addQuotes(self,text):
        return text.replace('\'\'','\'')