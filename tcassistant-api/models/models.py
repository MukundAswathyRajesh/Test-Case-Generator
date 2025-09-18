from enum import Enum
from pydantic import BaseModel, Field
from services.databaseServices.areasManagement import AreaDBManagement
from services.databaseServices.sourceManagement import SourceDBManagement
from shared.metadata_enums import Platforms

class TestCaseType(str,Enum):
    Functional="functional"
    API="api"
    UI="ui"

class UserQuestion(BaseModel):
    platform: str = Field(default="",examples=["Windows","Android","Apple","Linux","ChromeOS","Common"])
    testCaseType: TestCaseType = Field(default=TestCaseType.Functional,examples=[TestCaseType.Functional,TestCaseType.API,TestCaseType.UI])
    area: str=Field(default="",examples=["Profiles","Policies"])
    sources:list=Field(default=[])
    question: str = Field(examples=["Create a test case for device group creation."])

class UserRequest():
    platform: Platforms
    question: str
    testCaseType:TestCaseType
    areaId:int
    sourceIds:list[int]

    def __init__(self,question:UserQuestion): 
        self.question=question.question
        self.testCaseType=question.testCaseType
        self.areaId=AreaDBManagement().get_id_by_area(question.area)
        self.sourceIds=SourceDBManagement().get_source_ids(question.sources)
        try:     
            self.platform=Platforms[question.platform.capitalize()]
        except ValueError:
            self.platform=Platforms.Common
