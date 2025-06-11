from enum import Enum
from pydantic import BaseModel, Field

class TestCaseType(str,Enum):
    Functional="functional"
    API="api"
    UI="ui"

class UserQuestion(BaseModel):
    family: str = Field(default="",examples=["Windows","Android","Apple","Linux","ChromeOS"])
    testCaseType: TestCaseType = Field(default=TestCaseType.Functional,examples=[TestCaseType.Functional,TestCaseType.API,TestCaseType.UI])
    area: str=Field(default="",examples=["Profiles","Policies"])
    question: str = Field(examples=["Create a test case for device group creation."])