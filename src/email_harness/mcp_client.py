"""Week 3: connect the agent to MCP tools (TODO 8 and optional TODO 9)."""

from .helpers import async_helpers


def list_tools(server_url):
    """Return the MCP server's tools as dictionaries."""
    result = async_helpers.run_async(
        async_helpers.async_list_tools(server_url)
    )
    tools = []

    # Keep only the fields needed to describe each tool to Gemini.
    for tool in result.tools:
        tools.append(
            {
                "name": tool.name,
                "description": tool.description or "",
                "input_schema": tool.input_schema or {
                    "type": "object",
                    "properties": {},
                },
            }
        )

    return tools


def call_tool(server_url, tool_name, arguments):
    """Call one MCP tool and return its structured result or an error."""
    # TODO 8: call the named MCP tool and return its result.
    # Hint 1: use async_helpers.run_async with async_helpers.async_call_tool,
    #         passing server_url, tool_name and arguments.
    # Hint 2: check result.is_error. The result content can have multiple
    #         blocks, so implement a way to join their text for the error.
    # Hint 3: prefer result.structured_content when it exists; otherwise join
    #         text content and return it as {"result": ...}. Return failures as
    #         {"error": ...}.
    raise NotImplementedError("TODO 8: fill in call_tool in mcp_client.py")


def read_resource(server_url, resource_uri):
    """Read a text resource from an MCP server."""
    # OPTIONAL TODO 9: read a text resource from the MCP server.
    # Hint 1: use async_helpers.run_async with async_helpers.async_read_resource.
    # Hint 2: result.contents can contain multiple blocks. Join their text;
    #         implement this text-extraction logic yourself.
    # Hint 3: raise ValueError if the resource has no text to return.
    raise NotImplementedError("TODO 9 (optional): fill in read_resource in mcp_client.py")


def get_prompt(server_url, prompt_name, arguments=None):
    """Get a prompt from an MCP server and join its text messages."""
    # OPTIONAL TODO 9: get a prompt from the MCP server.
    # Hint 1: use async_helpers.run_async with async_helpers.async_get_prompt;
    #         pass {} when arguments is None.
    # Hint 2: collect the text from each message in result.messages and join
    #         the parts with a blank line.
    # Hint 3: raise ValueError if the prompt has no text messages.
    raise NotImplementedError("TODO 9 (optional): fill in get_prompt in mcp_client.py")
