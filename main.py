"""FastAPI surface for doc-genie."""
from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

import uvicorn
from agents import Runner, SQLiteSession
from dotenv import load_dotenv
from fastapi import FastAPI, File, HTTPException, UploadFile

load_dotenv()

from agent.emailer_agent import create_gmail_mcp_server
from agent.planner import create_planner
from models import AskRequest, AskResponse
from tools.docs_tool import UPLOADS

CONVERSATION_DB = "conversations.db"
app_state: dict = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("--- doc-genie startup ---")
    print("[lifespan] starting Gmail MCP server (npx ...)")
    gmail_server = create_gmail_mcp_server()
    await gmail_server.__aenter__()
    app_state["gmail_server"] = gmail_server
    app_state["planner"] = create_planner(gmail_server)
    print("--- doc-genie ready ---")
    yield
    print("--- doc-genie shutdown ---")
    if app_state.get("gmail_server"):
        try:
            await app_state["gmail_server"].__aexit__(None, None, None)
        except Exception as e:
            print(f"[lifespan] error stopping Gmail MCP: {e}")


app = FastAPI(title="doc-genie", lifespan=lifespan)


@app.post("/upload")
async def upload(file: UploadFile = File(...)) -> dict[str, str]:
    name = Path(file.filename).name
    dest = UPLOADS / name
    dest.write_bytes(await file.read())
    return {"saved": name}


@app.post("/ask", response_model=AskResponse)
async def ask(req: AskRequest) -> AskResponse:
    planner = app_state.get("planner")
    if not planner:
        raise HTTPException(status_code=503, detail="agent not initialized")
    session = SQLiteSession(session_id=req.session_id, db_path=CONVERSATION_DB)
    try:
        result = await Runner.run(starting_agent=planner, input=req.question, session=session)
        return AskResponse(answer=str(result.final_output), session_id=req.session_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/")
def root() -> dict[str, str]:
    return {"status": "doc-genie is running."}


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8001)
