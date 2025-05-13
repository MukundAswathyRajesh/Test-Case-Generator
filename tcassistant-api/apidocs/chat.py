
from flask_restful import Api, Resource
from flasgger import swag_from
from flask import Response, request, stream_with_context
from singleton import singleton
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from langchain_core.exceptions import OutputParserException

class UserQuestion(BaseModel):
    family: str = Field(default="",examples=["Windows","Android","Apple","Linux","ChromeOS"])
    testCasetype: str = Field(default="Functional",examples=["Functional","API","UI"])
    area: str=Field(default="",examples=["Profiles","Policies"])
    question: str = Field(examples=["Create a test case for device group creation."])

def GenerateURLText(urls):
    urlText="**Source URLS used for the test case**\n"
    urlMap={}
    for url in urls:
        if not urlMap.get(url):            
            urlMap[url]=True
            urlText+=f"- [{url}]({url})\n"
    return urlText+'\n'
'''
class Chat(Resource):
    @swag_from({
        "parameters": [
            {
            "name": "body",
            "in": "body",
            "type": "string",
            "required": "true",
            "default": "{\"model\":\"gemma3:4b\", \"question\":\"Create a test case to test device group creation.\"}",
            }
        ],
        'responses': {
            200: {
                'description': 'A status code 200 means successful and returns a message.',
                'content': {
                    'text/event-stream': 'Respose text'
                }
            },
            400: {
                'description': 'A status code 400 means invalid message and returns a message.',
                'content': {
                    'application/json': {
                        'examples': {
                            'example1': {
                                'summary': 'Successful response',
                                'value': {'message': 'Welcome GeeksforGeeks!!'}
                            }
                        }
                    }
                }
            }
        }
    })
    def post(self):
        """
        This endpoint accepts a JSON body with 'model' and 'question' keys and returns a response.
        """
        try:
            data = request.get_json()
            model = data.get('model')
            question = data.get('question')
            if not model or not question:
                return {'message': 'Both model and question are required.'}, 400
            if not singleton.rag.changeModel(model):
                return {'message': 'Invalid Model name'}, 400
            sourceUrls , docStream= singleton.rag.answerQuestion(question)
            def generate():
                yield GenerateURLText(sourceUrls)
                for chunk in docStream:
                    yield f"{chunk}"
            # Process the model and question here
            # response_message = f"Model: {model}, Question: {response}"
            headers = {
        "Content-Type": "text/event-stream",
        "Cache-Control": "no-cache",
        "Connection": "keep-alive",
            }

            return StreamingResponse(generate(), media_type="text/event-stream")
            #print("Here")
            #return {"result":f"{GenerateURLText(sourceUrls)}{docStream}"}, 200
        except Exception as e:
            #app.logger.exception("Error in /api/do-something")
            return {"error": str(e)}, 500
 '''           
def generateAnswer(item: UserQuestion):
    """
    This endpoint accepts a JSON body with 'model' and 'question' keys and returns a response.
    """
    try:
        if not item.question:
            return {'message': 'Question is required.'}, 400
        sourceUrls , docStream= singleton.rag.answerQuestion(item)
        async def generate():
            yield GenerateURLText(sourceUrls)
            try:
                async for chunk in docStream:
                    yield f"{chunk}"
            
            except OutputParserException as e:
                print("Parsing error in LLM response:", e)
            except Exception as e:
                print(f"Exception occured{e}")
                yield "LLM Exception occured"
        
        headers={"Content-Type": "text/event-stream","Cache-Control": "no-cache","Connection": "keep-alive",
        }
        return StreamingResponse(generate(), headers=headers, media_type="text/event-stream")

    except Exception as e:
        #app.logger.exception("Error in /api/do-something")
        return {"error": str(e)}, 500