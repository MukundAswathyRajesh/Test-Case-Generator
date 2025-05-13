from datetime import datetime
import os
from langchain_core.documents import Document
import requests
from bs4 import BeautifulSoup
import faiss
from langchain_ollama import OllamaEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.docstore.in_memory import InMemoryDocstore
from  langchain_ollama import ChatOllama, OllamaLLM
# from langchain.chains import create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate
# from langchain.chains import create_history_aware_retriever, create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
import re

from .sql_connection import SQLConnection
from .vector_store import VectorStoreConnection
import json

models=[
    'llama3.2:1b','gemma:2b','falcon3:1b','gemma:7b','gemma3:1b-it-q4_K_M','gemma3:1b','gemma3:4b'
]

class RAGBot:    
    model_name=models[4]
    ragLogPath="ragLogs.log"
    system_prompt="{context}"
    vstoreConnection=None
    sqlConnection=None
    chain=None

    def __init__(self):
        self.vstoreConnection=VectorStoreConnection()
        self.create_chain()
    def changeModel(self,model):
        if(model not in models):
            return False
        self.model_name=model
        self.chain=None
        self.create_chain()
        return True
    def fetchPromptAndModel(self):
        # Open the JSON file
        with open('appConfig.json', 'r') as file:
            # Load the content of the file into a Python dictionary
            data = json.load(file)
            model=data.get("model","")
            self.system_prompt=data.get("prompt",self.system_prompt)
            if(model != self.model_name):
                print(f"Setting{model}")
                changeModel(model)
       
    def create_chain(self):
        llm=OllamaLLM(model=self.model_name,num_thread=14,temperature=0.3,num_ctx=8192,keep_alive=-1)
        
        qa_prompt = ChatPromptTemplate.from_messages(
            [
                 ("system", self.system_prompt),
                # ("placeholder", "{chat_history}"),
                ("user", "Create Test cases for: \"{input}\""),
            ]
        )
        print("MODELL:",self.model_name)
        self.chain = create_stuff_documents_chain(llm, qa_prompt)
       
    def timeText(self,text):
        return f"{datetime.now()}: {text}"

    def answerQuestion(self,request):
    
        self.fetchPromptAndModel()
        docs,sourceUrls=self.vstoreConnection.findRelatedDocs(request.question)
        #with open('ragLogs.logs', 'a') as f:
         #   f.write(self.timeText("Fetched Docs. ")+'\n')
        for doc in docs:
            print(f"DOC FETCHED  :  {doc}\n\n") 
        return sourceUrls,self.chain.astream({"context":docs,"input":request.question})
        #return sourceUrls,self.chain.invoke({"context":docs,"input":question})
        #return [],""
    