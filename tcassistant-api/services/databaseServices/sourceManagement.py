from typing import List
from database.database_helper import DatabaseHelper

class SourceDBManagement:
    def __init__(self):   
        self.database_helper = DatabaseHelper('sources')
        ids=self.database_helper.fetch_by_filter(columns_str='id')
        if len(ids)==0:
            self.add_source('MC-Documentation',"MCDoc",'help')
            self.add_source('BDD-Feature-Files',"BDDScenarios","bddscenarios")
            self.add_source('Area-Overview',"AreaOverview","areaoverview")
            self.add_source('BDD-Overview',"BDDOverview","bddoverview")

    def add_source(self, source_type: str,db_name:str,table_name:str) -> int:
        if " " in source_type:
            raise ValueError("No spaces are allowed in Source Type.")
        return self.database_helper.insert_row_with_id((source_type,db_name+'.db',table_name))
    
    def get_sources(self) -> List[str]:
        return [row.get("source_name") for row in self.database_helper.fetch_all()]
    
    def get_source_by_id(self, id: int) -> str | None:
        row = self.database_helper.fetch_by_id(id)
        return row.get("source_name") if row else None
    
    def check_source_list(self, source_types: List[str]) -> tuple[bool, str]:
        sources = set(self.get_sources())
        for source in source_types:
            if source not in sources:
                return False, f"Invalid Source {source}"
        return True, ""
    
    def get_source_ids(self, source_types: List[str]) -> List[int]:
        sourceRows = self.database_helper.fetch_all()
        return [row["id"] for row in sourceRows if row["source_name"] in source_types]
