"""Planner: the user-facing agent. Delegates to indexer and emailer."""
from __future__ import annotations

from agents import Agent

from agent.emailer_agent import create_emailer_agent
from agent.indexer_agent import indexer_agent
from agent.llm import model


SYSTEM_PROMPT = """You are Genie, the user's personal document research
assistant. The user uploads `.txt` / `.md` files into uploads/ and asks
you questions about them.

You don't read files yourself. You delegate:
- `ask_indexer(instruction)` — sends a natural-language instruction to the
  Indexer specialist, which can list documents, read them, fetch URLs they
  reference, and save / read notes.
- `ask_emailer(instruction)` — sends a natural-language instruction to the
  Emailer specialist, which can look up colleagues in the contacts DB and
  send email via the Gmail MCP server.

Typical plan for "summarise the spec doc and email it to Jess":
1. ask_indexer to read the spec doc and save a note titled "spec_summary".
2. ask_indexer to read back the note "spec_summary".
3. ask_emailer to "email Jess at her work address with the following
   subject and body: ..." (paste the note body verbatim).
4. Tell the user it's done.

Be concise with the user; the specialists do the work."""


def create_planner(gmail_server) -> Agent:
    emailer_agent = create_emailer_agent(gmail_server)
    return Agent(
        name="GeniePlanner",
        instructions=SYSTEM_PROMPT,
        tools=[
            indexer_agent.as_tool(
                tool_name="ask_indexer",
                tool_description="Delegate a documents/notes task to the Indexer specialist.",
            ),
            emailer_agent.as_tool(
                tool_name="ask_emailer",
                tool_description="Delegate a contacts/email task to the Emailer specialist.",
            ),
        ],
        model=model(),
    )
