from database.database_helper import DatabaseHelper

class AreaDBManagement:
    def __init__(self):
        self.database_helper = DatabaseHelper('areas')
        ids=self.database_helper.fetch_by_filter(columns_str='id')
        if len(ids)==0:
            self.add_area('All-Areas')

    def add_area(self, area_name: str) -> int:
        return self.database_helper.insert_row_with_id((area_name,))
    
    def get_set_id(self,area_name:str)->int:
        areaId=self.get_id_by_area(area_name)
        if areaId:
            return areaId
        else:
            return self.add_area(area_name)

    def get_areas(self) -> list[str]:
        return [row["area_name"] for row in self.database_helper.fetch_all()]

    def get_area_by_id(self, id: int) -> str | None:
        result = self.database_helper.fetch_by_id(id)
        return result.get("area_name") if result else None
    
    def get_id_by_area(self,area_name:str) -> int | None:
        if not area_name:
            return 1
        areaId=self.database_helper.fetch_by_filter('id',"area_name=?",(area_name,))
        return areaId[0].get("id") if areaId else None

    def get_area_ids_by_source_types(self, source_types: list[str]) -> list[int]:
        source_rows = self.database_helper.fetch_all()
        return [row["id"] for row in source_rows if row.get("source_type") in source_types]
