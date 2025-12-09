from datetime import datetime
from  langchain_ollama import OllamaLLM
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate
# from .bdd_vector_store import BDDVectorStoreConnection
# from langchain.chains import LLMChain
# from ...RAG.sql_connection import SQLConnection
from .vector_store import VectorStoreConnection
from models.models import TestCaseType, UserRequest
import tiktoken
import logging

import json

modelNames={
    'llama3.2:1b':'',
    'gemma:2b':'',
    'falcon3:1b':'',
    'gemma:7b':'',
    'gemma3:1b-it-q4_K_M':'',
    'gemma3:1b':'google/gemma-3-1b-it',
    'gemma3:4b':'google/gemma-3-4b-it'
}

class RAGBot:    
    model_name='gemma3:1b'
    fetch_k=3
    sqlConnection=None
    llm=None
    
    vStoreConnection=None
    # bddVstoreConnection=None
    
    func_prompt="{context}"
    api_prompt="{context}"
    ui_prompt="{context}"
    scenario_prompt=""
    functionalChain=None
    apiChain=None
    uiChain=None
    scenarioChain=None
    
    request_logger=None

    def __init__(self):
        self.vStoreConnection=VectorStoreConnection()
        self.fetchPromptAndModel(TestCaseType.Functional)
        self.fetchPromptAndModel(TestCaseType.API)
        self.fetchPromptAndModel(TestCaseType.UI)
        self.fetchScenarioPrompt()
        self.request_logger = logging.getLogger("requests_logger")
        print("FASTAPI Initialized.")
    
    def readFile(self,path):
        prompt=""
        try:
            with open(path, 'r', encoding='utf-8') as prompt_file:
                prompt = prompt_file.read()
        except FileNotFoundError:
            print(f"Prompt file not found: {path}")
            prompt = "{context}"
        except Exception as e:
            print(f"Error reading prompt file {path}: {e}")
            prompt = "{context}"
        return prompt
        
    def changeModelandPrompt(self,model,prompt,testCaseType): 
        modelChanged = self.model_name != model
        self.model_name=model
        if(testCaseType == TestCaseType.Functional and (modelChanged or self.func_prompt != prompt)):
           self.func_prompt=prompt
           self.functionalChain=None
           self.createFuntionalChain()
        if(testCaseType == TestCaseType.API and (modelChanged or self.api_prompt != prompt)):            
            self.api_prompt=prompt
            self.apiChain=None
            self.createApiChain()
        elif(testCaseType == TestCaseType.UI and (modelChanged or self.ui_prompt != prompt)):            
           self.ui_prompt=prompt
           self.uiChain=None
           self.createUiChain()
    
    def fetchPromptAndModel(self,testCaseType:TestCaseType):
        # Open the JSON file
        with open('appConfig.json', 'r') as file:
            data = json.load(file)
            model=data.get("model","")
            self.fetch_k=data.get("fetch_k",3)
            promptPath=data.get("promptPaths",{}).get(testCaseType.value,"")
            prompt=self.readFile(promptPath)
            self.changeModelandPrompt(model,prompt,testCaseType)
    
    def fetchScenarioPrompt(self):
        # Open the JSON file
        with open('appConfig.json', 'r') as file:
            data = json.load(file)
            promptPath=data.get("promptPaths",{}).get("scenario","")
            prompt=self.readFile(promptPath)
            self.scenarioChain=None
            self.scenario_prompt=prompt
            self.createScenarioChain()

    def initLLMModel(self):
        if(self.llm is None):
            self.llm=OllamaLLM(model=self.model_name,num_thread=14,temperature=0.3,num_ctx=6144,keep_alive=-1,num_gpu=0)
       
    def createFuntionalChain(self):
        self.initLLMModel()        
        qa_prompt = ChatPromptTemplate.from_messages(
            [
                 ("system", self.func_prompt),
                ("user", "Create Test cases for: \"{input}\""),
            ]
        )
        try:
            self.functionalChain = create_stuff_documents_chain(self.llm, qa_prompt)
        except Exception as e:
            print("Exception Occured")
        print("Functional TestCase Chain created with Model",self.model_name)

    def createScenarioChain(self):
        self.initLLMModel()
        scenario_prompt=ChatPromptTemplate.from_messages(
            [
                ("system", self.scenario_prompt),
                ("user", "Context (For Reference Only): \"{context}\" \nCreate Scenarios for the following input: \"{input}\".\n Scenario List:"),
            ]
        )
        try:
            self.scenarioChain = scenario_prompt | self.llm
        except Exception as e:
            print("Exception Occured. Error: ",e)
        print("Scenario Chain created with Model",self.model_name)

    def createApiChain(self):
        self.initLLMModel()
        qa_prompt = ChatPromptTemplate.from_messages(
            [
                 ("system", self.api_prompt),
                ("user", "Area OverView:\n{areaOverview}\n\nContext:\n[Documentation Context]\n{doccontext}\n\n[Feature Files Context]\n{bddcontext}\n\nCreate Feature File for: \"{scenarios}\""),
            ]
        )
        try:
            self.apiChain = qa_prompt | self.llm
        except Exception as e:
            print("Exception Occured. Error: ",e)
        print("APIChain created with Model",self.model_name)

    def createUiChain(self):
        self.initLLMModel()        
        qa_prompt = ChatPromptTemplate.from_messages(
            [
                 ("system", self.ui_prompt),
                ("user", "Context: \"{context}\".\nCreate UI Test cases for: \"{input}\" "),
            ]
        )
        try:
            self.uiChain = create_stuff_documents_chain(self.llm, qa_prompt)
        except Exception as e:
            print("Exception Occured Error:",e)
        print("UI Chain created with Model",self.model_name)

    def estimate_tokens(self,prompt,request,docs):
        encoding = tiktoken.get_encoding("gpt2")        
        tokens = encoding.encode(f"{prompt}{request.question}{docs}")
        return len(tokens)
    
    def get_string_from_docs(self,docs):
        return " ".join([doc.page_content for doc in docs])
        
    async def answerQuestion(self,request : UserRequest):        
        self.request_logger.info(f"CHAT API Request: {request.testCaseType.value} {request.question}")
        self.fetchPromptAndModel(request.testCaseType)
        if(request.testCaseType == TestCaseType.Functional):
            docs,sourceUrls= await self.vStoreConnection.findRelatedDocs(request,self.fetch_k)
            return sourceUrls,self.functionalChain.astream({"context":docs,"input":request.question})
        if(request.testCaseType == TestCaseType.API):
            originalQuestion = request.question
            request.question = await self.vStoreConnection.findQuestionSummary(request.question)
            bdddocs,bddsourceFiles= await self.vStoreConnection.findRelatedFeatureFiles(request,self.fetch_k)
            mcdocs,mcsourceFiles= await self.vStoreConnection.findRelatedDocContext(request,2)
            areaOverview=self.vStoreConnection.findAreaOverview(request.areaId)
            self.request_logger.info(f"Request Token Count: {self.estimate_tokens(self.api_prompt+areaOverview, request,[bdddocs,mcdocs])}")
            print(f"Request Token Count: {self.estimate_tokens(self.api_prompt+areaOverview, request,[bdddocs,mcdocs])}")
            print(self.api_prompt,{"areaOverview":areaOverview,"doccontext":mcdocs,"bddcontext":bdddocs,"input":request.question})
            scenarios = self.scenarioChain.invoke({"context":mcdocs,"input":originalQuestion})
            print(scenarios)
            return bddsourceFiles+mcsourceFiles,self.apiChain.astream({"areaOverview":areaOverview,"doccontext":mcdocs,"bddcontext":bdddocs,"scenarios":scenarios})
        if(request.testCaseType == TestCaseType.UI):
            return [], self.uiChain.astream({"context":[],"input":request.question})
        return [],[]