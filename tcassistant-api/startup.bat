cd /d C:\TCAssistant\tcassistant-api
uvicorn app:app --reload --host 0.0.0.0 --port 8000 --log-config logging.yaml