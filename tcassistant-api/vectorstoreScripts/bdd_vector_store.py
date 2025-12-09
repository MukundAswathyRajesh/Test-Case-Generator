import os
import re
import requests
from git import Repo
from requests.auth import HTTPBasicAuth
import getpass
import sys
from langchain_core.documents import Document

from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma # FAISS
from langchain_community.docstore.in_memory import InMemoryDocstore
import faiss


SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, '..'))
sys.path.append(PROJECT_ROOT)
from services.databaseServices.sourceManagement import SourceDBManagement
from services.databaseServices.areasManagement import AreaDBManagement
from services.databaseServices.indexManagement import IndexDBManagement

from services.databaseServices.bDDRepoManagement import BDDRepoDBManagement
from services.databaseServices.chunkManagement import ChunkDBManagement
from shared.metadata_enums import Platforms

class BDDVectorStoreConnection:
    persist_directory = "../vectorstore"

    # urlDirectoryPath="urlList.txt"
    sourceId = 2
    vectorstore=None
    chunkConnection=None
    sqlConnection=None
    repoSqlConnection=None    
    indexDBConnection=None
    areaDBConnection=None
    fileCount=0
    chunkCount=0
    fileCount1=0

    def __init__(self):

        self.chunkConnection=ChunkDBManagement()
        self.repoSqlConnection=BDDRepoDBManagement()
        self.indexDBConnection = IndexDBManagement()  
        self.areaDBConnection=AreaDBManagement() 
        self.sourceDBConnection=SourceDBManagement() 
        self.getVStore()
        
    def getVStore(self):        
        embeddings = OllamaEmbeddings(model="nomic-embed-text") 
        self.vectorstore = Chroma(
            persist_directory=self.persist_directory,
            embedding_function=embeddings,
            collection_name="SOTI"  # Should match the one used when saving
        )
        self.clean_vstore()

    def clean_vstore(self):
        print("Deleting Existing entries for the source.")
        ids = self.indexDBConnection.get_ids_by_source(self.sourceId)
        if ids:
            self.vectorstore.delete(ids=[f"{self.sourceId}.{id}" for id in ids] )
            self.chunkConnection.clearTable(self.sourceId)
            self.indexDBConnection.delete_ids_by_source(self.sourceId)
        print("Deleted all existing entries")

    def findRelatedDocs(self,question,k):
        similardocs=self.vectorstore.similarity_search_with_score(question,k=k)
        print(similardocs)
        sourceUrls=[]
        docs=[]
        for doc in similardocs:
            sourceUrls.append(doc[0].metadata["source"])
            docs.append(Document(page_content=self.sqlConnection.getText(doc[0].metadata["doc_id"]),metadata=doc[0].metadata))
        return docs, sourceUrls
    
    def findPlatform(self,filePath:str):
        for platform in Platforms:
            if(platform.value in filePath):
                return platform
            
    def add_scenario_chunk(self,filePath,scenarioChunks:dict):
        for scenario in scenarioChunks.keys():
            self.chunkCount+=1             
            id = self.chunkConnection.addChunk(scenarioChunks[scenario][0],self.sourceId)
            doc_id= f"{self.sourceId}.{id}"
            area_id=self.areaDBConnection.get_set_id(scenarioChunks[scenario][2])
            try:
                platform_id=Platforms[scenarioChunks[scenario][1].capitalize()].value
            except KeyError:
                platform_id=Platforms.Common.value
            self.indexDBConnection.add_index(
                chunk_id=id,
                platform_id=platform_id ,
                area_id= area_id,
                source_id=self.sourceId
            )
            self.vectorstore.add_texts(texts=[scenario],metadatas=[{"source": filePath,'sourceType':self.sourceId,'area':area_id,'platform':platform_id,'chunkId':id}],ids=[doc_id])

    def clone_repo(self,repo_url, repo_name,rootPath, failed_repos):
        clone_url = f'{repo_url}'
        repo_path = os.path.join(f'{rootPath}\\', repo_name)
        try:
            print(f"Cloning repository: {repo_name}")
            if not os.path.exists(repo_path):
                Repo.clone_from(clone_url, repo_path)
                print(f"Cloned repository: {repo_name}")
            else:
                print(f"Repository {repo_name} already exists.")
        except Exception as e:
            print(f"Failed to clone repository: {repo_name} - {e}")
            failed_repos.append(repo_name)

    def find_scenario_chunks(self,file_path):
        intro=''
        featureTitle=''
        scenarioChunkTitle=''
        scenarioTitle=''
        currentScenario=''
        currentChunk=''
        scenarioChunks={}
        isIntro=True
        platform=''
        area=''
        try:
            with open(file_path, 'r') as file:
                for line in file:
                    #Removes extra newlines, spaces and BOM(ï»¿)
                    line=line.strip('\n').strip().replace("ï»¿","")
                    
                    #Adding before upgrade to intro for upgrade BDDs
                    if line.startswith('@'):
                        if(line.startswith('@BeforeUpgrade')):
                            isIntro=True
                        if(line.startswith('@AfterUpgrade')):
                            isIntro=False
                    
                    if line.startswith('@Platform'):
                            platform=line.removeprefix('@Platform-')
                    if line.startswith('@Component'):
                            area=line.removeprefix('@Component-')

                    #Handling scenario titles and scenario seperations
                    if line.startswith(("Scenario:", "Scenario Outline:")) and not isIntro:
                        if(len(currentChunk)+len(intro)+len(currentScenario)<4000):
                            currentChunk+=currentScenario
                            scenarioChunkTitle+=scenarioTitle
                            scenarioChunkTitle+='\n'
                        else:
                            scenarioChunks[f"{featureTitle}\n{scenarioChunkTitle}"]=(f"{intro}\n{currentChunk}",platform,area)
                            scenarioChunkTitle=scenarioTitle
                            currentChunk=currentScenario
                        scenarioTitle=line
                        currentScenario=''

                    #Addition of each line to intro or scenario content
                    if(isIntro):
                        intro+=line
                        intro+='\n'
                    elif not line.startswith('#'):        
                        currentScenario+=line
                        currentScenario+='\n'

                    if line.startswith(("Feature:")):
                        self.fileCount+=1
                        featureTitle=line
                        isIntro=False

                    #Commented Feature
                    elif re.search("^#(#| )*Feature:",line):
                        return {}
                print(platform,area)
                scenarioChunks[f"{featureTitle}\n{scenarioChunkTitle}"]=(f"{intro}\n{currentChunk}",platform,area)
                            
        except FileNotFoundError:
            print(f"The file at {file_path} was not found.")
        except IOError:
            print(f"An error occurred while reading the file at {file_path}.")
        return scenarioChunks


    def find_and_add_to_vectorstore(self,root_path,repo_path):
        processed_files = set()  
        for root, dirs, files in os.walk(root_path+repo_path):
            for file in files:
                if file.endswith("feature"):
                    file_path = os.path.join(root, file)
                    # Skip if file has already been processed
                    if file_path in processed_files:
                        continue
                    try:
                        print(f"Found: File: {file_path}, File Name: {file} Files Processed = ({self.fileCount1}/3018)")
                        self.fileCount1+=1
                        scenario_chunks=self.find_scenario_chunks(file_path)
                        relative_file_path= file_path.removeprefix(root_path)
                        self.add_scenario_chunk(relative_file_path,scenario_chunks)
                        processed_files.add(file_path)
                    except UnicodeDecodeError:
                        print(f"UnicodeDecodeError: Unable to read {file_path}")
        # self.clean_vstore()
        # self.chunkConnection.finalizeUpdate()

    def authenticate_ghe(self,username, password, base_url):
        """Authenticate GitHub Enterprise with the provided username and password."""
        if base_url.endswith('/'):
            base_url = base_url[:-1]

        auth_url = f'{base_url}/api/v3/user'
        
        try:
            response = requests.get(auth_url, auth=HTTPBasicAuth(username, password))
            
            if response.status_code == 200:
                print("Successfully authenticated to GitHub Enterprise.")
                return
            else:
                response.raise_for_status()  # This will raise an HTTPError for bad responses
        except requests.exceptions.HTTPError as errh:
            print(f"HTTP Error: {errh}")
            print("Wrong username or password.")
        except requests.exceptions.ConnectionError as errc:
            print(f"Error Connecting: {errc}")
        except requests.exceptions.Timeout as errt:
            print(f"Timeout Error: {errt}")
        except requests.exceptions.RequestException as err:
            print(f"Unexpected Error: {err}")
        os.system('pause')
        sys.exit(1)

    def get_repos(self,username, password, entity, base_url, is_org=True):
        repos = []
        page = 1
        
        try:
            while True:
                if is_org:
                    url = f'{base_url}/api/v3/orgs/{entity}/repos?page={page}&per_page=200'
                else:
                    url = f'{base_url}/api/v3/users/{entity}/repos?page={page}&per_page=100'
                
                response = requests.get(url, auth=HTTPBasicAuth(username, password))
                response.raise_for_status()  # This will raise an HTTPError for bad responses (4xx and 5xx)
                
                page_repos = response.json()
                if not page_repos:
                    break
                
                repos.extend(page_repos)
                page += 1

        except requests.exceptions.HTTPError as http_err:
            print(f"HTTP error occurred: {http_err}")
        except requests.exceptions.ConnectionError as conn_err:
            print(f"Connection error occurred: {conn_err}")
        except requests.exceptions.Timeout as timeout_err:
            print(f"Timeout error occurred: {timeout_err}")
        except requests.exceptions.RequestException as req_err:
            print(f"An error occurred: {req_err}")
        except Exception as e:
            print(f"Failed to fetch repositories: {e}")

        return repos

    def get_matching_repositories(self,username, password, base_url, owner,cloneRepos=False):
        if(cloneRepos):
            repoDetails = self.get_repos(username, password, owner, base_url, is_org=True)            
            repos = [
                repo['name'] for repo in repoDetails
            ] 
            self.repoSqlConnection.clear_repos()           
            for repo in repos:
                self.repoSqlConnection.add_repo(repo)
        else:
            repos=self.repoSqlConnection.get_repos()
        return repos

    def save_bdds_to_vectorstore(self,rootPath):
        cloneRepos = input("\nDo you want to Clone/Update Repos from GHE (y/n) (Default: n)").strip() in ['Y','y',"Yes","YES","yes"]
        username=""
        password=""
        ghe_url = "https://ghe.soti.net"
        owner = "MobiControl"

        if(cloneRepos):
            username = input("Enter your GitHub Enterprise username: ")
            password = getpass.getpass("Enter your GitHub Enterprise password: ")
            self.authenticate_ghe(username, password, ghe_url)
            # Finding all repos
        matching_repos = self.get_matching_repositories(username, password, ghe_url, owner,cloneRepos)
        failed_repos=[] 

        for repo_name in matching_repos:
            # Cloning each Repo            
            if(cloneRepos):
                repo_url = f'{ghe_url}/{owner}/{repo_name}'
                self.clone_repo(repo_url, repo_name, rootPath, failed_repos)
            self.find_and_add_to_vectorstore(rootPath,repo_name)
        print(f"Active Feature Count={self.fileCount}, Chunk Count={self.chunkCount}, File Count= {self.fileCount1}")


# Main execution ##
#Addition to this vector store is done using save_bdds_to_vectorstore() method, which can accessible only by manually calling as shown below.
print("""
**********************************************************************************************************
    Feature File Vector DB creation tool
**********************************************************************************************************

Pre-requisites for the program:
1. You should have internet access with SOTI VPN connected.
2. You should have access to GHE Repos.
2. You should run the program in the root folder of MobiControlBackend Repo.
3. MobiControlBackend Repo should have the latest code. (For updated results)
4. For other nuget repos, either you should NOT have the cloned repository, or should have the latest code.
      
***********************************************************************************************************
      
""")
pattern = r"^[a-zA-Z]:\\(?:[^\\/:*?\"<>|\r\n]+\\)*([^\\/:*?\"<>|\r\n]+)?\\?$"
rootPath = input("Enter the Parent Folder path for your MobiControlBackend Code. (Eg: C:\\Users\\usera\\source\\repos) : ")
while not re.fullmatch(pattern, rootPath):
    rootPath =input("Incorrect format. Please enter the path in the format X:\\XXX\\XXX (Eg: C:\\Users\\usera\\source\\repos) : ")
if not rootPath.endswith('\\'):
    rootPath = rootPath + '\\'
bddvsConnection=BDDVectorStoreConnection()
bddvsConnection.save_bdds_to_vectorstore(rootPath)