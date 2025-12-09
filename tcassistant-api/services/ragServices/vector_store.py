import json
import os
from langchain_core.documents import Document
import requests
from bs4 import BeautifulSoup
import faiss
from langchain_ollama import OllamaEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_community.docstore.in_memory import InMemoryDocstore
from langchain_ollama import OllamaLLM
import re

from models.models import UserQuestion, UserRequest
from services.databaseServices.chunkManagement import ChunkDBManagement
from services.databaseServices.indexManagement import IndexDBManagement
from services.databaseServices.sourceManagement import SourceDBManagement
from services.databaseServices.areasManagement import AreaDBManagement
from shared.metadata_enums import Platforms


class VectorStoreConnection:
    persist_directory = "vectorstore"
    vectorstore = None
    chunkDBManager = None
    summarizerPrompt = ""
    sourceManager=None
    areaManager=None

    def __init__(self):
        self.getVStore()
        self.fetchSummarizerPrompt()
        self.chunkDBManager = ChunkDBManagement()
        self.areaManager=AreaDBManagement()
        self.sourceManager = SourceDBManagement()

    def getVStore(self):
        embeddings = OllamaEmbeddings(model="nomic-embed-text")
        self.vectorstore = Chroma(
            persist_directory=self.persist_directory,
            embedding_function=embeddings,
            collection_name="SOTI",
        )
        # TODO: Edit this function, edit BDD vectorstore file
    def findAreaOverview(self,areaId):
        idb=IndexDBManagement()
        chunk_id=idb.get_chunkid_by_filter(where_clause="source_id=? and area_id=?",params=(3,areaId) )
        chunk='Not Available'
        if(chunk_id):
            chunk=self.chunkDBManager.getChunkById(chunk_id,3)
        return chunk

    async def findRelatedDocs(
        self,
        request: UserRequest,
        k,
        sourceIds=[]
    ):
        if not sourceIds:
            sourceIds=request.sourceIds
        filterList = [{"sourceType": {"$in": sourceIds}}]
        if request.areaId != 1:
            filterList.append({"area": {"$in": [request.areaId,1]}})
        if request.platform != Platforms.Common:
            filterList.append({"platform": {"$in": [request.platform.value,Platforms.Common.value]}})
        filter = {}
        if len(filterList) > 1:
            filter = {"$and": filterList}
        else:
            filter = filterList[0]
        similardocs = self.vectorstore.similarity_search_with_score(
            request.question, k=15, filter=filter
        )
        sourceUrls = []
        docs = []
        for doc in similardocs:
            if((doc[1]<0.6 and len(docs)<k) or len(docs)==0):
                sourceTypeId = doc[0].metadata.get("sourceType", "")
                sourceType=self.sourceManager.get_source_by_id(sourceTypeId)
                areaId = doc[0].metadata.get("area", "")
                area=self.areaManager.get_area_by_id(areaId)
                platformId = doc[0].metadata.get("platform", "")
                platform=Platforms(platformId).name
                chunkId = doc[0].metadata.get("chunkId", "")
                sourceUrls.append(doc[0].metadata.get("source", ""))
                print(doc[1])
                docs.append(f"Document:\nDocument Type:{sourceType}\nArea: {area}\nPlatform: {platform}\nDocument Content: {self.chunkDBManager.getChunkById(chunkId, sourceTypeId)}\n\n")
                if(len(docs)>=k):
                    break
        return docs, sourceUrls
    
    
    async def findRelatedFeatureFiles(
        self,
        request: UserRequest,
        k,
    ):
        return await self.findRelatedDocs(request,k,[2])
    
    
    async def findRelatedDocContext(
        self,
        request: UserRequest,
        k,
    ):
        return await self.findRelatedDocs(request,k,[1])
    
    async def findQuestionSummary(self,input):
        extractedInput =await OllamaLLM(model="gemma3:4b").ainvoke(
            f"{self.summarizerPrompt}\nInput: \"{input}\""
        )
        print(f"QUE: {extractedInput}")
        return extractedInput
    
    def fetchSummarizerPrompt(self):        
        with open('appConfig.json', 'r') as file:
            data = json.load(file)
            promptPath=data.get("promptPaths",{}).get("inputSummary","")
            try:
                with open(promptPath, 'r', encoding='utf-8') as prompt_file:
                    self.summarizerPrompt = prompt_file.read()
            except FileNotFoundError:
                print(f"Prompt file not found: {promptPath}")
                self.summarizerPrompt = ""
            except Exception as e:
                print(f"Error reading prompt file {promptPath}: {e}")
                self.summarizerPrompt = ""
    