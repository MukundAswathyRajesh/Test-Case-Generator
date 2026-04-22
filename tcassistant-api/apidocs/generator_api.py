from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from agents.input_agent import InputAgent
from services.llm.llm_client import LLMClient


app = FastAPI(title="Test Case Generator API")


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:4200",
        "http://127.0.0.1:4200"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class JiraPayload(BaseModel):
    ticket_url: str = ""
    updates: str = ""


class MetadataPayload(BaseModel):
    source: str = "ui"
    timestamp: str = ""


class TestCaseGeneratorRequest(BaseModel):
    feature_name: str = ""
    feature_type: str = ""
    feature_description: str = ""

    user_type: str = ""
    platform: str = ""
    device_state: str = ""
    deployment_type: str = ""

    scenario: str = ""
    additional_context: str = ""

    jira: JiraPayload = Field(default_factory=JiraPayload)

    test_data: str = ""
    output_mode: str = "ADO"

    metadata: MetadataPayload = Field(default_factory=MetadataPayload)


def load_master_prompt() -> str:
    prompt_path = Path(__file__).resolve().parent.parent / "prompts" / "masterPrompt.txt"
    print("Resolved prompt path:", prompt_path)
    print("Prompt exists:", prompt_path.exists())
    return prompt_path.read_text(encoding="utf-8")


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "message": "Generator backend is running"
    }


@app.post("/generate-test-cases")
async def generate_test_cases(payload: TestCaseGeneratorRequest):
    try:
        input_agent = InputAgent()
        llm_client = LLMClient(model="qwen3.5:4b")

        raw_payload = payload.model_dump()
        print("RAW PAYLOAD:", raw_payload)

        master_prompt = load_master_prompt()

        processed = input_agent.process(raw_payload, master_prompt)

        if processed["status"] == "error":
            return processed

        normalized = processed["normalized_input"]
        final_prompt = processed["final_prompt"]

        print("NORMALIZED INPUT:", normalized)
        print("FINAL PROMPT PREVIEW:\n", final_prompt[:2000])

        generated_text = llm_client.generate("Generate 2 short login test cases.")

        return {
            "status": "success",
            "message": "Test cases generated successfully",
            "normalized_input": normalized,
            "generated_text": generated_text
        }

    except Exception as e:
        print("ERROR:", str(e))
        return {
            "status": "error",
            "message": str(e)
        }