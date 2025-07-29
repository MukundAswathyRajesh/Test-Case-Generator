from datetime import datetime
from  langchain_ollama import OllamaLLM
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate
from .bdd_vector_store import BDDVectorStoreConnection
from langchain.chains import LLMChain
from .sql_connection import SQLConnection
from .vector_store import VectorStoreConnection
from models.models import TestCaseType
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
    ragLogPath="ragLogs.log"
    fetch_k=3
    sqlConnection=None
    llm=None
    
    helpVstoreConnection=None
    bddVstoreConnection=None
    
    func_prompt="{context}"
    api_prompt="{context}"
    ui_prompt="{context}"
    functionalChain=None
    apiChain=None
    uiChain=None
    
    request_logger=None

    def __init__(self):
        self.helpVstoreConnection=VectorStoreConnection()
        self.bddVstoreConnection=BDDVectorStoreConnection()
        # self.fetchPromptAndModel(TestCaseType.Functional)
        self.fetchPromptAndModel(TestCaseType.API)
        self.fetchPromptAndModel(TestCaseType.UI)
        
        self.request_logger = logging.getLogger("requests_logger")
        
    def changeModelandPrompt(self,model,prompt,testCaseType): 
        modelChanged = self.model_name != model
        self.model_name=model
        #if(testCaseType == TestCaseType.Functional and (modelChanged or self.func_prompt != prompt)):
         #   self.func_prompt=prompt
          #  self.functionalChain=None
           # self.createFuntionalChain()
        if(testCaseType == TestCaseType.API and (modelChanged or self.api_prompt != prompt)):            
            self.api_prompt=prompt
            self.apiChain=None
            self.createApiChain()
        elif(testCaseType == TestCaseType.UI and (modelChanged or self.ui_prompt != prompt)):            
           self.ui_prompt=prompt
           self.uiChain=None
           self.createUiChain()
    
    def fetchPromptAndModel(self,testCaseType):
        # Open the JSON file
        with open('appConfig.json', 'r') as file:
            data = json.load(file)
            model=data.get("model","")
            self.fetch_k=data.get("fetch_k",3)
            promptPath=data.get("promptPaths",{}).get(testCaseType,"")
            try:
                with open(promptPath, 'r', encoding='utf-8') as prompt_file:
                    prompt = prompt_file.read()
            except FileNotFoundError:
                print(f"Prompt file not found: {promptPath}")
                prompt = "{context}"
            except Exception as e:
                print(f"Error reading prompt file {promptPath}: {e}")
                prompt = "{context}"
            self.changeModelandPrompt(model,prompt,testCaseType)
    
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

    def createApiChain(self):
        self.initLLMModel()
        qa_prompt = ChatPromptTemplate.from_messages(
            [
                 ("system", self.api_prompt),
                ("user", "{context}. Create Feature Files for: \"{input}\""),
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
                ("user", "Create UI Test cases for: \"{input}\""),
            ]
        )
        try:
            self.uiChain = create_stuff_documents_chain(self.llm, qa_prompt)
        except Exception as e:
            print("Exception Occured")
        print("UI Chain created with Model",self.model_name)

    def estimate_tokens(self,prompt,request):
        encoding = tiktoken.get_encoding("gpt2")        
        tokens = encoding.encode(prompt + request.question)
        return len(tokens)
        
    def answerQuestion(self,request):        
        self.request_logger.info(f"CHAT API Request: {request.testCaseType} {request.question}")
        self.fetchPromptAndModel(request.testCaseType)
        if(request.testCaseType == TestCaseType.Functional):
            docs,sourceUrls=self.helpVstoreConnection.findRelatedDocs(request.question,self.fetch_k)
            return sourceUrls,self.functionalChain.astream({"context":docs,"input":request.question})
        if(request.testCaseType == TestCaseType.API):
            self.request_logger.info(f"Request Token Count: {self.estimate_tokens(self.api_prompt, request)}")
            docs,sourceFiles=self.bddVstoreConnection.findRelatedDocs(request.question,self.fetch_k)
            return sourceFiles,self.apiChain.astream({"context":docs,"input":request.question})
            #return [],self.apiChain.astream({"context":[],"input":request.question})
        if(request.testCaseType == TestCaseType.UI):
            #docs,sourceFiles=self.bddVstoreConnection.findRelatedDocs(request.question,self.fetch_k)
            return sourceFiles,self.uiChain.astream({"context":[],"input":request.question})
        return [],[]