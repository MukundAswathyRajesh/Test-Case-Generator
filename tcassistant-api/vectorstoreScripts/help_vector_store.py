import os
import sys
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

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, '..'))
sys.path.append(PROJECT_ROOT)

from services.databaseServices.chunkManagement import ChunkDBManagement
from services.databaseServices.indexManagement import IndexDBManagement
from shared.metadata_enums import Platforms
# from RAG.sql_connection import SQLConnection, IndexDBConnection

class HelpVectorStore:
    persist_directory = "../vectorstore"
    # urlDirectoryPath="urlList.txt"
    sourceId=1
    vectorstore = None
    indexDBConnection=None
    chunkConnection=None
    count = 0
    doc_ids = []
    finalUrlCount = 1400 #Approximate Count

    initialUrl=''
    
    rootPathList = []

    def __init__(self,url):
        self.initialUrl=url
        # self.sqlConnection = SQLConnection(self.sourceType.value)
        self.indexDBConnection = IndexDBManagement()
        self.chunkConnection=ChunkDBManagement()
        self.setRootPathList()
        self.getVStore()

    def setRootPathList(self):
        parts = self.initialUrl.split("/")
        self.rootPathList = parts[:-1]  
        
    def getVStore(self):        
        embeddings = OllamaEmbeddings(model="nomic-embed-text") 
        self.vectorstore = Chroma(
            persist_directory=self.persist_directory,
            embedding_function=embeddings,
            collection_name="SOTI" 
        )
        self.clean_vstore()
        
    def clean_vstore(self):
        print("Deleting Existing entries for the source.")
        ids = self.indexDBConnection.get_ids_by_source(self.sourceId)
        print(ids)
        if ids:
            self.vectorstore.delete(ids=[f"{self.sourceId}.{id}" for id in ids] )
            self.chunkConnection.clearTable(self.sourceId)
            self.indexDBConnection.delete_ids_by_source(self.sourceId)
        print("Deleted all existing entries")

    def add_text(self, text, url):
        id = self.chunkConnection.addChunk(text,self.sourceId)
        doc_id= f"{self.sourceId}.{id}"
        platform_id=Platforms.Common.value
        area_id=1
        self.indexDBConnection.add_index(
                chunk_id=id,
                platform_id=platform_id ,
                area_id= area_id,
                source_id=self.sourceId
            )
            
        summary = OllamaLLM(model="gemma:2b").invoke(
            'Summarize the following text in 2 or 3 lines and print only the sumarized text. Summarized text should mention all topics covered. "'
            + text
            + '"'
        )
        summary = re.sub(r"^(Sure,([a-zA-Z]|[0-9]| |\')+:( |\n)*)+", "", summary)
        print("URL: ", url, ", Adding:", summary)
        self.vectorstore.add_texts(texts=[summary],metadatas=[{"source": url,'sourceType':self.sourceId,'area':area_id,'platform':platform_id,'chunkId':id}],ids=[doc_id])


    def filter_content(self, main_content):
        formatted_text = main_content
        formatted_text = re.sub("\nSearch\n", " ", formatted_text)
        formatted_text = re.sub(r"\n+", " ", formatted_text)
        formatted_text = re.sub(r"\*+", " ", formatted_text)
        formatted_text = re.sub(r"\t+", " ", formatted_text)
        formatted_text = re.sub(r"  +", " ", formatted_text)
        formatted_text = re.sub("!SPLIT!", "", formatted_text)
        formatted_text = re.sub("Jump to main content", "", formatted_text)
        formatted_text = re.sub("Welcome to SOTI MobiControl", "", formatted_text)
        return formatted_text

    def fetch_all_links(self, url='',  visited=None, initial=True, path=''):
        if visited is None:
            visited = set()
        if not url:
            url=self.initialUrl
        if not path:
            path=self.rootPathList
        url = url.split("#")[0]
        if url in visited:
            return []
        # if initial:
        #     file = open(self.urlDirectoryPath, "w") # For deleting existing contents
        #     file.close()
        # with open(self.urlDirectoryPath, 'a') as f:
        #     f.write(url+'\n')
        visited.add(url)
        response = requests.get(url)
        if response.status_code != 200:
            return []
        soup = BeautifulSoup(response.text, "html.parser")
        links = []
        htmltext = response.text

        htmltext = re.sub(
            r"<header.*?>.*?</header>", " ", htmltext, count=2, flags=re.DOTALL
        )
        htmltext = re.sub(r"<nav.*?>.*?</nav>", " ", htmltext, flags=re.DOTALL)
        htmltext = re.sub(r"</section>", "!SPLIT!</section>", htmltext)
        htmltext = re.sub(r"</ul>", "!SPLIT!</ul>", htmltext)
        htmltext = re.sub(r"</ol>", "!SPLIT!</ol>", htmltext)
        htmltext = re.sub(r"</article>", "!SPLIT!</article>", htmltext)
        htmltext = re.sub(r"</table>", "!SPLIT!</table>", htmltext)
        htmltext = re.sub(r"</tr>", "!SPLIT!</tr>", htmltext)
        soup = BeautifulSoup(htmltext, "html.parser")
        firstParagraph = self.filter_content(soup.text.split("!SPLIT!")[0])
        for script in soup(["script", "style", "header", "nav"]):
            script.decompose()

        for a_tag in soup.find_all("a", href=True):
            link = a_tag["href"]
            if not link.startswith(("http", "mailto:", "#")):
                currentPathList = path
                while link.startswith("../"):
                    currentPathList = currentPathList[:-1]
                    link = link[3:]
                finalUrl = "/".join(currentPathList) + "/" + link
                currentPathList = finalUrl.split("/")[:-1]
                links.append(finalUrl)
                links.extend(
                    self.fetch_all_links(finalUrl, visited, False, currentPathList)
                )
        splitter = RecursiveCharacterTextSplitter(
            separators=["!SPLIT!"],
            chunk_size=4000,
        )
        docs = splitter.split_text(soup.text)
        for i in range(len(docs)):
            text = self.filter_content(docs[i])
            if i > 0:
                text = firstParagraph + "\n" + text
            self.add_text(text, url)
            break

        self.count += 1
        print(f"\n{self.count}/{self.finalUrlCount} URLs processed\n")
        if initial:
            self.count = 0
            # self.vectorstore.save_local(self.persist_directory)
        return links


# Main execution ##
# Addition to this vector store is done using save_bdds_to_vectorstore() method, which can accessible only by manually calling as shown below.
print(
    """
**********************************************************************************************************
    Help Page Vector DB creation tool
**********************************************************************************************************

Pre-requisites for the program:
1. You should have internet access.
      
***********************************************************************************************************
      
"""
)

version = input("Enter the MC Version for the help document. (Eg: 2025.1) : ")
while not re.fullmatch(r"^\d{4}\.\d$",version):
    version =input("Incorrect format. Please enter the version in the format 20XX.X (Eg: 2025.1) : ")

url = f"https://www.soti.net/mc/help/v{version}/en/start.html"
print(f"Fetching data starting from {url}")

helpVectorStore = HelpVectorStore(url)
helpVectorStore.fetch_all_links()
