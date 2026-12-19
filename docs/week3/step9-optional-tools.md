# Step 9: optional MCP resources and prompts

This step is **optional**. You will add client functions for reading MCP
resources and getting prompts. The email MCP server does not provide either
feature, so you cannot try these functions with it. They are useful with
other MCP servers that offer resources or prompts.

Finish [step 8](step8-tool-calling.md) first.

## What is new since step 8

- **Resources** provide data under a URI, such as a document or schema. The
  client decides when to read it.
- **Prompts** are named templates that a client can request, sometimes with
  arguments.
- **Client functions.** The async wrappers are already in
  `helpers/async_helpers.py`; you will write the functions that call them.

A tool performs an action, such as searching emails. A resource provides
data, and a prompt provides a reusable message template. A server must
support a resource or prompt before a client can request one.

## Read the code

Open [`src/email_harness/mcp_client.py`](../../src/email_harness/mcp_client.py)
and find `read_resource` and `get_prompt`. Their async operations are
already in
[`async_helpers.py`](../../src/email_harness/helpers/async_helpers.py):
`async_read_resource` and `async_get_prompt`.

The email server in `src/email_mcp/server.py` registers tools, not
resources or prompts. That is why this step is optional. The tests use fake
responses instead of calling the email server.

## Fill in optional TODO 9

Finish both functions in `mcp_client.py`.

**`read_resource(server_url, resource_uri)`**

1. Pass `async_helpers.async_read_resource(server_url, resource_uri)` to
   `async_helpers.run_async`.
2. Collect text from the result's content blocks and join it with newlines.
3. Raise `ValueError` if none of the blocks contain text.

**`get_prompt(server_url, prompt_name, arguments=None)`**

1. If `arguments` is `None`, pass `{}` to
   `async_helpers.async_get_prompt`.
2. Run the async call with `async_helpers.run_async`.
3. Collect the text from the prompt messages and join it with a blank line.
4. Raise `ValueError` if there is no text.

## Check optional TODO 9

Run the resource and prompt tests from the repository root.

macOS/Linux:

```sh
.venv/bin/python -m unittest discover -s tests -p "test_email_harness.py" -k Optional -v
```

Windows (PowerShell):

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_email_harness.py" -k Optional -v
```

Until you finish TODO 9, both test classes are skipped. Once you implement
it, five tests check how text is joined, what happens when text is missing,
and how prompt arguments are passed. The tests use fake results, so they do
not need a server with resources or prompts.

## If it does not work

- Both test classes are skipped: the functions still raise their
  `NotImplementedError` placeholders.
- A test says there is no text: skip blocks without text, then raise
  `ValueError` if nothing remains.
- A prompt test fails when arguments are omitted: pass `{}` to the async
  helper instead of `None`.
- The email server has no resources or prompts: that is expected. Try these
  functions with a different MCP server that supports them.

## References

- [MCP: Resources](https://modelcontextprotocol.io/docs/concepts/resources):
  data a server makes available to clients.
- [MCP: Prompts](https://modelcontextprotocol.io/docs/concepts/prompts):
  prompt templates a server makes available to clients.
- [MCP Python SDK: first steps](https://py.sdk.modelcontextprotocol.io/get-started/first-steps/):
  an introduction to MCP clients and servers.
