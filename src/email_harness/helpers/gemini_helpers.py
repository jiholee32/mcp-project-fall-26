"""Convert MCP tool descriptions into Gemini function declarations."""


def build_gemini_tools(mcp_tools):
    """Build the tools configuration expected by Gemini's generate_content."""
    declarations = []

    # Gemini needs each MCP tool's name, description, and input schema.
    for tool in mcp_tools:
        declarations.append(
            {
                "name": tool["name"],
                "description": tool.get("description") or "MCP tool",
                "parameters_json_schema": tool.get("input_schema") or {
                    "type": "object",
                    "properties": {},
                },
            }
        )

    if not declarations:
        return []

    # Gemini expects all function declarations inside one tools entry.
    return [{"function_declarations": declarations}]
