from fastapi.responses import StreamingResponse
from langchain_core.exceptions import OutputParserException
from services.databaseServices.sourceManagement import SourceDBManagement
from singleton import singleton
from models.models import UserQuestion, UserRequest


def GenerateURLText(urls):
    urlText="**Source URLS used for the test case**\n"
    urlMap={}
    for url in urls:
        if not urlMap.get(url):            
            urlMap[url]=True
            urlText+=f"- [{url}]({url})\n"
    return urlText+'\n'
        
def generateAnswer(item: UserQuestion):
    try:
        if not item.testCaseType:
            return {'message': 'Invalid Test Case Type.'}, 400            
        if not item.question:
            return {'message': 'Question is required.'}, 400
        if not item.sources:
            return {'message':'Atleast 1 source is required.'}
        
        sourceDBManager=SourceDBManagement()
        sourceCheckResult=sourceDBManager.check_source_list(item.sources)
        if(not sourceCheckResult[0]):
            return {"message":sourceCheckResult[1]}
        userRequestObject=UserRequest(item)
        if userRequestObject.areaId is None:
            return {'message':'Invalid Area ID.'}
        if not userRequestObject.sourceIds:
            return {'message':'Invalid Source ID.'}
        sourceUrls , docStream= singleton.rag.answerQuestion(userRequestObject)
        if not hasattr(docStream, "__aiter__"):
            return {"error": "LLM Failed to generate response."}, 500
        async def generate():
            yield GenerateURLText(sourceUrls)
            try:
                async for chunk in docStream:
                    yield f"{chunk}"            
            except OutputParserException as e:
                yield "Parsing error occured in LLM response"
            except Exception as e:
                yield f"LLM Exception occured. Error: {str(e)}"        
        headers={
            "Content-Type": "text/event-stream","Cache-Control": "no-cache","Connection": "keep-alive",
            }
        return StreamingResponse(generate(), headers=headers, media_type="text/event-stream")
    except Exception as e:
        return {"error": str(e)}, 500