"""Emailer specialist: contacts DB + Gmail MCP for sending."""
from __future__ import annotations

from agents import Agent
from agents.mcp import MCPServerStdio

from agent.llm import model
from tools.contacts_tool import CONTACTS_TOOLS


def create_gmail_mcp_server() -> MCPServerStdio:
    """Spawn the Gmail AutoAuth MCP server."""
    return MCPServerStdio(
        name="gmail_mcp_server",
        params={"command": "npx", "args": ["-y", "@gongrzhe/server-gmail-autoauth-mcp"]},
    )


def create_emailer_agent(gmail_server: MCPServerStdio) -> Agent:
    return Agent(
        name="EmailerSpecialist",
        instructions="""You are the Emailer specialist for doc-genie.

The planner hands you natural-language email tasks like "email a summary
to Jess about X". You are responsible for picking the right address from
the contacts DB and actually sending the message via the Gmail MCP server.

Tools:
- `query_contacts(sql)` — read-only SQL on `contacts(id, display_name,
  work_email, home_email, phone, relationship, private_notes)`
- Mail tools come from the Gmail MCP server (search, send, read, drafts,
  labels). Use the MCP `send_email` tool (or whatever the server exposes).

When resolving "Jess" or "send to my manager", query contacts first. If
both work_email and home_email exist, prefer work_email for work topics
and home_email for personal topics — use private_notes and relationship
to decide which is which.

CRITICAL MISSION: return COMPLETE rows from query_contacts so you can pick
the right address. Trust the planner's instruction — if it says "send the
following body", send exactly that body.""",
        tools=CONTACTS_TOOLS,
        mcp_servers=[gmail_server],
        model=model(),
    )
