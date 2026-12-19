# Step 6: set up the Gemini API key

In this step you pull down Week 3, install its dependencies, set up a Gemini
API key with your UCI Google account, and check that the key works. You will
use Gemini in steps 7 and 8. There is no Python code to write yet.

Finish [step 5](../week2/step5-redaction.md) first.

## Get week 3

Save your Week 2 work and merge the club's Week 3 changes, as in the
README's [Save your work and get new weeks](../../README.md#save-your-work-and-get-new-weeks):

```sh
git commit -am "Finish week 2"
git fetch upstream
git merge --no-edit upstream/main
git push
```

Then reinstall the project from the repository root:

macOS/Linux:

```sh
.venv/bin/python -m pip install -e .
```

Windows (PowerShell):

```powershell
.\.venv\Scripts\python.exe -m pip install -e .
```

Week 3 adds the Gemini Python SDK, the `email_harness` package, and
`scripts/test_gemini_api.py`. Reinstalling adds the SDK and makes the
`email-harness` command available in `.venv`. Your Week 2 code stays in
place.

## What is new since step 5

- **Gemini API access.** The key authenticates requests to Gemini. Keep it
  private, like a password.
- **A local agent harness.** In steps 7 and 8, your program will ask Gemini
  when to use the MCP server's tools.
- **A test script.** `scripts/test_gemini_api.py` sends one request to check
  that the key and SDK work.

## Get a key from Google AI Studio

Use your **@uci.edu Google account** for this project.

1. Open [Google AI Studio API keys](https://aistudio.google.com/api-keys).
   Sign in with your UCI account if prompted.
   <img src="images/gemini-aistudio-dashboard.png" alt="Google AI Studio Dashboard" width="760"> 
2. A default API key should already exist under the free tier, so you can copy that one 
   if you prefer. Otherwise you can create a new key by clicking **Create API key**. You may be prompted to select a project or create a new one. If you create a new project, give it a name and click **Create**.
3. Copy the long **API Key** string given.

The key lets the SDK send requests to Google's Gemini API. It is tied to a
Google Cloud project, which has its own quotas and billing settings. Check
the limits for your project before making requests.

## Put the key in `.env`

The project reads settings from `.env` in the repository root. You probably
already have this file from the ngrok setup. **Do not replace it**; it may
contain your ngrok authtoken. Open it and add or update the `GEMINI_API_KEY`
line:

```dotenv
GEMINI_API_KEY=paste-your-key-here
MCP_SERVER_URL="http://127.0.0.1:8000/mcp"
```

Replace `paste-your-key-here` with the copied value. Do not add spaces around
the `=`. Keep the quotes around the MCP URL. If you do not have a `.env`
file, copy `.env.example` to `.env` first, then edit the copy.

The test script calls `load_dotenv()` to load `.env` into the program's
environment. When it creates a client, the Google Gen AI SDK reads
`GEMINI_API_KEY` from there. Git ignores `.env`, so do not commit it, paste
the key into source code, or show it in a screenshot. If you expose the key,
revoke it in AI Studio and create another one.

## Check that the key works

Run the smoke test from the repository root.

macOS/Linux:

```sh
.venv/bin/python scripts/test_gemini_api.py
```

Windows (PowerShell):

```powershell
.\.venv\Scripts\python.exe scripts\test_gemini_api.py
```

The script sends one request asking Gemini to reply with “Gemini is
working.” If the request succeeds, it prints Gemini's response. This checks
your key, network connection, and installed SDK; it does not start the MCP
server or agent.

The script uses `gemini-3.5-flash`. Google marks that model as deprecated
and currently routes requests to `gemini-3.6-flash`. If you get a
model-name error, the script needs an updated model ID; a new API key will
not fix it.

## If it does not work

- `Set GEMINI_API_KEY` or an authentication error: check that `.env` is in
  the repository root and that the variable name and key are correct.
- AI Studio says you cannot create a key or project: ask the course staff
  or your UCI account administrator about access. Do not use someone else's
  credentials.
- `ModuleNotFoundError: No module named 'google'`: run the Week 3 install
  command above with the Python inside `.venv`.
- A quota, project, or billing error: check the selected project and its
  limits in AI Studio.
- Before sharing an error message, check that it does not contain your API
  key.

## References

- [Google AI Studio: Using Gemini API keys](https://aistudio.google.com/docs/api-key):
  create and manage API keys.
- [Google Gen AI Python SDK](https://googleapis.github.io/python-genai/):
  install the SDK and configure a client with `GEMINI_API_KEY`.
- [Gemini API: Models](https://aistudio.google.com/docs/models):
  check model names and availability.
- [Python: `os.environ`](https://docs.python.org/3/library/os.html#os.environ):
  environment variables used by Python programs.
