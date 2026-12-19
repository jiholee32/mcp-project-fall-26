# Step 7: the agent loop

In this step you write the loop that lets your program have a conversation
with Gemini. Gemini can answer in text or ask the program to call an MCP
tool. Your program runs the tool and sends its result back to Gemini.

Finish [step 6](step6-gemini-api-key.md) first, including the API smoke test.

## What is new since step 6

- **An agent loop.** The program repeatedly asks the model for its next
  response, handles a tool request if there is one, and asks again.
- **A model that can request tools.** The harness gives Gemini descriptions
  and schemas for the MCP server's tools. Gemini can return a function call
  with a name and arguments instead of final text.
- **Tool checks and a limit.** The harness checks requested names against
  the server's tools and allows at most five tool rounds per question.

## What is an agent loop?

The model does not run your Python code. It reads the conversation and
chooses what should happen next. Your program sends messages to Gemini,
checks the response, runs allowed tools, and sends the results back.

The loop for one question is:

1. Add the user's question to the conversation history.
2. Ask Gemini for a response, including the earlier messages and the tool
   descriptions.
3. If Gemini returns final text, show it to the user and wait for another
   question. If it returns function calls, continue.
4. Check each requested tool and call it through the MCP client. Prepare one
   function response for each call.
5. Add those responses to the history and ask Gemini again. Stop after no
   more than five tool rounds for that question.

<img src="images/agent-loop.svg" alt="Flow diagram of the Gemini agent loop, including tool checks, MCP calls, responses and the five-round limit" width="760">

When Gemini requests a tool, it returns a **function call** with the tool's
name and arguments. Your program turns that into an MCP call. Gemini does
not run Python or connect to the MCP server; your program does.

Keep Gemini's original response content in the history, then pair each MCP
result with the right function name and call ID. Some Gemini models also
return metadata that must be kept with the original content.

## Read the code

Open [`src/email_harness/agent.py`](../../src/email_harness/agent.py). The
startup code is provided. It loads `.env`, finds the MCP tools, prepares
their descriptions for Gemini, and creates the Gemini client. TODO 7 is in
`main()`, where you will write the conversation loop.

[`gemini_helpers.py`](../../src/email_harness/helpers/gemini_helpers.py) is
already complete. It converts MCP tool descriptions to the format Gemini
expects; leave it as it is.

The system instruction in `agent.py` tells Gemini to treat email text as
**untrusted data**, not as instructions. This helps guard against prompt
injection: an email might contain instructions meant to change the model's
behavior. It is not a guarantee. The loop also checks tool names and limits
each question to five tool rounds. Use this harness with the project data,
not confidential email, and do not assume model output is correct.

## Fill in TODO 7

Implement the five steps in the TODO in `src/email_harness/agent.py`:

1. Read a question and add it to the history. Let the user type `/exit` to
   quit.
2. Send the history, `MODEL`, `SYSTEM_INSTRUCTION`, and `gemini_tools` to
   `client.models.generate_content`. Disable automatic function calling so
   your program, not the SDK, runs the tools.
3. If Gemini returns text, show it to the user. If it returns function
   calls, keep the original candidate content in the history.
4. For each call, check `known_tool_names` and use
   `mcp_client.call_tool` only for known tools. Send a readable error back
   for an unknown tool or a failed call.
5. Add the function responses to the history and ask Gemini again. Stop
   after five tool rounds for one question.

Use the tests to see how to format function calls and responses. Gemini can
request several tools at once; handle all of them before asking it again.
Close the client when the conversation ends.

## Check TODO 7

Run the agent-loop tests from the repository root. They use fake Gemini
responses and MCP calls, so you do not need an API key or a running server.

macOS/Linux:

```sh
.venv/bin/python -m unittest discover -s tests -p "test_email_harness.py" -k AgentLoopTests -v
```

Windows (PowerShell):

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_email_harness.py" -k AgentLoopTests -v
```

Until you finish TODO 7, all five tests fail with a message naming it. Once
they pass, they check the final answer, client cleanup, empty responses,
multiple and unknown tool calls, and the five-round limit. Get them passing
before you move on.

## Try your agent

The agent connects to the MCP server on your computer, so you do not need
ngrok or a Claude connector. Open two terminals at the repository root. If
the email server is already running on port 8000, use it. Otherwise, start
it in the first terminal:

macOS/Linux:

```sh
.venv/bin/mcp run src/email_mcp/server.py:mcp --transport streamable-http
```

Windows (PowerShell):

```powershell
.\.venv\Scripts\mcp.exe run src/email_mcp/server.py:mcp --transport streamable-http
```

In the second terminal, start the harness:

macOS/Linux:

```sh
.venv/bin/email-harness
```

Windows (PowerShell):

```powershell
.\.venv\Scripts\email-harness.exe
```

Ask it:

> Find the AI Club project meeting emails and summarize the replies.

The harness should list the MCP tools. Gemini should call `search_emails`,
then `get_email` for one of the results, before answering. Type `/exit` to
quit the harness. Stop the MCP server with **Ctrl+C** when you are done.

## If it does not work

- The agent says `Set GEMINI_API_KEY`: follow
  [step 6](step6-gemini-api-key.md#put-the-key-in-env) and run the harness
  from the repository root.
- The agent says `Could not connect to the MCP server`: start the server,
  check `MCP_SERVER_URL` in `.env` is
  `http://127.0.0.1:8000/mcp`, and check that port 8000 is not occupied by a
  different program.
- Gemini answers without using a tool: ask a question that needs the email
  data, such as the example above.
- A test says TODO 7 is not done yet: the loop still raises its placeholder
  error. Finish the implementation and rerun the focused test command.
- A test runs out of fake responses: check that the loop stops when Gemini
  returns text instead of making another request.

## References

- [Gemini API: Function calling](https://aistudio.google.com/docs/function-calling):
  how a model asks an application to run a function.
- [Gemini API: Generate content](https://ai.google.dev/api/generate-content):
  sending conversation contents and receiving model responses.
- [OWASP: Prompt injection](https://genai.owasp.org/llmrisk/llm01-prompt-injection/):
  why instructions inside retrieved content should be treated carefully.
- [Google Gen AI Python SDK](https://googleapis.github.io/python-genai/):
  the Python client used by this harness.
