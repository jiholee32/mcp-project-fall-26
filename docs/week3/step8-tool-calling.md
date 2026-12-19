# Step 8: call MCP tools

In step 7 you wrote the agent loop. Now you will implement the MCP client
function that calls a tool and returns a result the agent can send to Gemini.

Finish [step 7](step7-agent-loop.md) first.

## What is new since step 7

- **A client wrapper.** The agent calls a regular synchronous function, but
  the MCP SDK uses asynchronous calls.
- **Different kinds of results.** A tool can return structured data, text,
  or an error. The wrapper returns each in a format the agent can use.
- **Results back to Gemini.** The agent sends each result with the matching
  function call, then continues the loop.

## How the MCP client and async helper work

The async functions are already written in
[`async_helpers.py`](../../src/email_harness/helpers/async_helpers.py). A
tool call works like this:

1. `mcp_client.call_tool()` passes the server URL, tool name, and arguments
   to `async_helpers.async_call_tool(...)`.
2. `async_helpers.run_async(...)` runs the coroutine and waits for it to
   finish.
3. `async_call_tool()` opens an MCP `Client`, calls the server tool, and
   closes the client.
4. The result comes back to `call_tool()`, which prepares it for the agent.

The agent loop is synchronous, so `run_async()` lets it use the MCP SDK's
async calls without adding `await` throughout the loop. You only need to
implement the wrapper in `mcp_client.py`.

## Read the result shape

An MCP result may include `structured_content`. Return it when it is
present. Otherwise, `content` may contain several blocks. Collect the text
from those blocks, join it with newline characters, and return it in a
dictionary such as `{"result": "first part\nsecond part"}`.

If `result.is_error` is true, return the error text in an `{"error": ...}`
dictionary. The agent will send it back to Gemini. If the error has no text,
return a short message that names the tool.

## Fill in TODO 8

Open [`src/email_harness/mcp_client.py`](../../src/email_harness/mcp_client.py)
and finish `call_tool`:

1. Use `async_helpers.run_async` with
   `async_helpers.async_call_tool(server_url, tool_name, arguments)`.
2. If `result.is_error` is true, collect the text from its content blocks
   and return `{"error": ...}`. Use a short fallback message if there is no
   text.
3. For a successful result, return `result.structured_content` when it is
   present.
4. Otherwise, gather the text from all text blocks and return it as
   `{"result": ...}`.

The starter code does not include a `_content_to_text` helper. In this
TODO, collect text from multiple blocks and skip blocks that have no text.

## Check TODO 8

Run the MCP tool-call tests from the repository root. They use fake results,
so you do not need an API key, server, or network connection.

macOS/Linux:

```sh
.venv/bin/python -m unittest discover -s tests -p "test_email_harness.py" -k MCPCallToolTests -v
```

Windows (PowerShell):

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_email_harness.py" -k MCPCallToolTests -v
```

Until you finish TODO 8, all four tests fail with a message naming it. Once
they pass, they check structured results, joined text, readable errors, and
the no-text fallback.

## Try it with the agent

With the email MCP server running on port 8000, start the harness in a
second terminal:

macOS/Linux:

```sh
.venv/bin/email-harness
```

Windows (PowerShell):

```powershell
.\.venv\Scripts\email-harness.exe
```

Ask:

> Search for the AI Club project meeting emails and summarize the first result.

Watch the terminal and the conversation: Gemini requests a tool, the
wrapper sends it to the server, and the result goes back to Gemini. Gemini
may call several tools before answering. Type `/exit` to quit.

## If it does not work

- The tests say TODO 8 is not done: replace the `NotImplementedError` in
  `call_tool` and rerun them.
- A text result is empty: collect text from every block and skip blocks
  without text.
- The agent reports an MCP error: make sure the server is running at the URL
  in `.env` and check the server terminal for its error message.
- A structured result looks like a string: return `structured_content`
  directly when it is available.
- The MCP result is an error: return it as `{"error": ...}` for the agent
  to send back to Gemini.

## References

- [MCP Python SDK: first steps](https://py.sdk.modelcontextprotocol.io/get-started/first-steps/):
  the Python SDK's client/server model.
- [MCP: architecture](https://modelcontextprotocol.io/docs/learn/architecture):
  how hosts, clients and servers fit together.
- [Python: `asyncio`](https://docs.python.org/3/library/asyncio.html):
  Python's asynchronous programming library.
- [Gemini API: Function calling](https://aistudio.google.com/docs/function-calling):
  how an application handles model-requested function calls.
