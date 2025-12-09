import os
import sys
import re
import os
import tempfile
import subprocess

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, '..'))
sys.path.append(PROJECT_ROOT)

from services.databaseServices.chunkManagement import ChunkDBManagement
from services.databaseServices.indexManagement import IndexDBManagement
from services.databaseServices.areasManagement import AreaDBManagement
from services.databaseServices.sourceManagement import SourceDBManagement
from shared.metadata_enums import Platforms
# from RAG.sql_connection import SQLConnection, IndexDBConnection

class BDDOverviewDBManagement:
    sourceId=3
    indexDBConnection=None
    chunkConnection=None

    def __init__(self):
        self.indexDBConnection = IndexDBManagement()
        self.chunkConnection = ChunkDBManagement()

    def get_input_from_textfile(self):
        # Create a temporary text file
        with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as tmp:
            filename = tmp.name

        # Open the text editor
        editor = os.getenv('EDITOR', 'notepad' if os.name == 'nt' else 'nano')
        subprocess.call([editor, filename])

        # Read what the user wrote
        with open(filename, 'r', encoding='utf-8') as file:
            content = file.read().strip()

        # Clean up (optional)
        os.unlink(filename)

        return content

    def add_text(self, text, areaids):
        chunk_id = self.chunkConnection.addChunk(text,self.sourceId)
        areaIdStrList=",".join(str(a) for a in areaids)
        self.chunkConnection.clearTable(self.sourceId)
        self.indexDBConnection.delete_ids_by_filter(where_clause=f"source_id=? and area_id in ({areaIdStrList})",params=(self.sourceId,))
        platform_id=Platforms.Common.value
        for areaid in areaids:
            self.indexDBConnection.add_index(
                    chunk_id=chunk_id,
                    platform_id=platform_id ,
                    area_id= areaid,
                    source_id=self.sourceId
                )
           



# Main execution ##
# Addition to this vector store is done using save_bdds_to_vectorstore() method, which can accessible only by manually calling as shown below.
print(
    """
**********************************************************************************************************
    Overview Helper
**********************************************************************************************************
Provide overview for different areas in MobiControl to provide better context.      
***********************************************************************************************************
      
"""
)
overviewHelper=BDDOverviewDBManagement()
areaDBHelper=AreaDBManagement()
areas= areaDBHelper.get_areas()
print("AREAS:\n")
ind=1
for area in areas:
    print(f"{ind}: {area}")
    ind+=1
inputIndex=input("Enter area id to update (Multiple areas can be provided by seprating with commas)\n")
inputIndices=[int(a.strip()) for a in inputIndex.split(",")]
for i in inputIndices:
    if(i < 1 or i>len(areas)):
        print(f"Invalid area index {i}.")
else:
    print("\nInput the overview in the opened text file.")
    overview=overviewHelper.get_input_from_textfile()
    overviewHelper.add_text(overview,[areaDBHelper.get_id_by_area(areas[i-1]) for i in inputIndices])
    print(f"Area Overview saved for {", ".join([areas[i-1] for i in inputIndices])}")
