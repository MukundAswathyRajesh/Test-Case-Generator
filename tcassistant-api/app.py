from flask import Flask, request
from flask_restful import Api
from flasgger import Swagger
from fastapi.middleware.cors import CORSMiddleware
from apidocs.chat import generateAnswer, UserQuestion
from fastapi.responses import HTMLResponse, PlainTextResponse, StreamingResponse
from apidocs.welcome import getTestt, getWelcome
#from apidocs.update_data import Revise
from RAG.rag import RAGBot
# from werkzeug.middleware.proxy_fix import ProxyFix
from singleton import singleton
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
import os
import logging
from logging.handlers import RotatingFileHandler

if not os.path.exists('logs'):
    os.mkdir('logs')

file_handler = RotatingFileHandler('error_log.log', maxBytes=102400, backupCount=10)
file_handler.setLevel(logging.ERROR)

formatter = logging.Formatter('%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]')
file_handler.setFormatter(formatter)


app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],  # 👈 your Angular frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# app.wsgi_app = ProxyFix(
#     app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1
# )
#api = Api(app)

# Configuring Swagger
#app.config['SWAGGER'] = {
 #   'title': 'My API',
  #  'uiversion': 3
#}

#app.logger.addHandler(file_handler)
#app.logger.setLevel(logging.ERROR)


#swagger = Swagger(app)
singleton.rag=RAGBot()


#api.add_resource(Welcome, '/')
#api.add_resource(Chat, '/chat')
#api.add_resource(Revise, '/revise')
@app.get("/", response_class=HTMLResponse)
def welcome():
    return getWelcome()

@app.post("/generate")
async def answer(item: UserQuestion):
    return generateAnswer(item)
    
@app.options("/generate")
async def answerOptions(item: UserQuestion):
    return {"message": "Success"}
#@app.errorhandler(500)
def internal_error(exception):
    #app.logger.debug("Exceptioned")
    #app.logger.exception(exception)
    return "Internal Server Error", 500


#app.logger.debug("Not Exceptioned")
#if __name__ == '__main__':
   # serve(app, host='0.0.0.0', port=5000, threads=6)
