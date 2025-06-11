from datetime import datetime
from  langchain_ollama import OllamaLLM
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate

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
            data = json.load(file)
            model=data.get("model","")
            self.system_prompt=data.get("prompt",self.system_prompt)
            if(model != self.model_name):
                print(f"Setting{model}")
                self.changeModel(model)
       
    def create_chain(self):
        llm=OllamaLLM(model=self.model_name,num_thread=14,temperature=0.3,num_ctx=8192,keep_alive=-1)
        
        qa_prompt = ChatPromptTemplate.from_messages(
            [
                 ("system", self.system_prompt),
                # ("placeholder", "{chat_history}"),
                ("user", "Create Test cases for: \"{input}\""),
            ]
        )
        self.chain = create_stuff_documents_chain(llm, qa_prompt)
        print("Chain created with Model",self.model_name)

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
    