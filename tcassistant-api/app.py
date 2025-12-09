from fastapi.middleware.cors import CORSMiddleware
from apidocs.chat import generateAnswer, UserQuestion
from fastapi.responses import HTMLResponse
from apidocs.fields import getAreasfromDB, getPlatformsfromEnum, getSourcesfromDB
from apidocs.welcome import getWelcome
from services.ragServices.rag import RAGBot
from singleton import singleton
from fastapi import FastAPI


app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
singleton.rag=RAGBot()

# API Paths

@app.get("/", response_class=HTMLResponse)
def welcome():
    return getWelcome()

@app.post("/generate")
async def answer(item: UserQuestion):
    return await generateAnswer(item)
    
@app.options("/generate")
async def answerOptions(item: UserQuestion):
    return {"message": "Success"}

@app.get("/areas")
def getAreas():
    return getAreasfromDB()

@app.get("/platforms")
def getPlatforms():
    return getPlatformsfromEnum()

@app.get("/sources")
def getPlatforms():
    return getSourcesfromDB()

@app.put("/revise")
def welcome():
    return getWelcome()
#if __name__ == '__main__':
   # serve(app, host='0.0.0.0', port=5000, threads=6)
