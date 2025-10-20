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

    def findRelatedDocs(
        self,
        request: UserRequest,
        k,
    ):
        filterList = [{"sourceType": {"$in": request.sourceIds}}]
        if request.areaId != 0:
            filterList.append({"area": {"$eq": request.areaId}})
        if request.platform != Platforms.Common:
            filterList.append({"platform": {"$eq": request.platform.value}})
        filter = {}
        if len(filterList) > 1:
            filter = {"$and": filterList}
        else:
            filter = filterList[0]
        similardocs = self.vectorstore.similarity_search_with_score(
            request.question, k=k, filter=filter
        )
        sourceUrls = []
        docs = []
        for doc in similardocs:
            sourceType = doc[0].metadata.get("sourceType", "")
            chunkId = doc[0].metadata.get("chunkId", "")
            sourceUrls.append(doc[0].metadata.get("source", ""))
            docs.append(
                Document(
                    page_content=self.chunkDBManager.getChunkById(chunkId, sourceType),
                    metadata=doc[0].metadata,
                )
            )
        return docs, sourceUrls
