from services.databaseServices.areasManagement import AreaDBManagement
from services.databaseServices.sourceManagement import SourceDBManagement
from shared.metadata_enums import Platforms

def getAreasfromDB():
    dbConnection = AreaDBManagement()
    return dbConnection.get_areas()

def getPlatformsfromEnum():
    return [platform.name for platform in Platforms]

def getSourcesfromDB():
    dbConnection=SourceDBManagement()
    return dbConnection.get_sources()