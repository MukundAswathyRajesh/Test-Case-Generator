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
from shared.metadata_enums import Platforms


class VectorStoreConnection:
    persist_directory = "vectorstore"
    vectorstore = None
    chunkDBManager = None

    def __init__(self):
        self.getVStore()
        self.chunkDBManager = ChunkDBManagement()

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

    def findRelatedDocs(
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
            request.question, k=10, filter=filter
        )
        sourceUrls = []
        docs = []
        for doc in similardocs:
            if((doc[1]<0.6 and len(docs)<=k) or len(docs)==0):
                sourceType = doc[0].metadata.get("sourceType", "")
                chunkId = doc[0].metadata.get("chunkId", "")
                sourceUrls.append(doc[0].metadata.get("source", ""))
                print(doc[1])
                docs.append(
                    Document(
                        page_content=self.chunkDBManager.getChunkById(chunkId, sourceType),
                        metadata=doc[0].metadata,
                    )
            )
        return docs, sourceUrls
    
    
    def findRelatedFeatureFiles(
        self,
        request: UserRequest,
        k,
    ):
        return self.findRelatedDocs(request,k,[2])
    
    
    def findRelatedDocContext(
        self,
        request: UserRequest,
        k,
    ):
        return self.findRelatedDocs(request,k,[1])