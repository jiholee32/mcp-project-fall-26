"""Week 3 tests for the Gemini agent and its MCP client."""

from contextlib import redirect_stdout
import io
import os
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from email_harness import agent, mcp_client
from email_harness.helpers import async_helpers

MCP_URL = "http://127.0.0.1:8000/mcp"
# Limit used by the agent-loop tests to check the tool-call guardrail.
MAX_TOOL_ROUNDS = 5


def text_response(text):
    """A fake Gemini response with text and no function calls."""
    content = SimpleNamespace(parts=[SimpleNamespace(function_call=None)])
    candidate = SimpleNamespace(content=content)
    return SimpleNamespace(candidates=[candidate], text=text) #mimic the gemini response


def function_call_response(*calls):
    """A fake Gemini response containing one or more function calls."""
    parts = []
    for name, arguments, call_id in calls:
        function_call = SimpleNamespace(name=name, args=arguments, id=call_id)
        parts.append(SimpleNamespace(function_call=function_call))
    content = SimpleNamespace(parts=parts)
    candidate = SimpleNamespace(content=content)
    return SimpleNamespace(candidates=[candidate], text=None)


class FakeModels:
    """Return prepared responses and keep a snapshot of every request."""

    def __init__(self, responses):
        self.responses = iter(responses)
        self.requests = []

    def generate_content(self, **request):
        request["contents"] = list(request["contents"])
        self.requests.append(request)
        return next(self.responses)


class FakeGeminiClient:
    """A Gemini client that uses prepared responses instead of the API."""

    def __init__(self, responses):
        self.models = FakeModels(responses)
        self.closed = False

    def close(self):
        self.closed = True


def run_agent(
    responses,
    user_inputs,
    *,
    mcp_tools=None,
    call_tool_result=None,
    call_tool_error=None,
    server_url=MCP_URL,
):
    """Run agent.main with fake input, Gemini responses and MCP tools."""
    if mcp_tools is None:
        mcp_tools = [
            {
                "name": "search_emails",
                "description": "Search emails",
                "input_schema": {"type": "object", "properties": {}},
            }
        ]

    client = FakeGeminiClient(responses)
    output = io.StringIO()
    with (
        patch.object(agent, "load_dotenv"),
        patch.dict(
            os.environ,
            {"GEMINI_API_KEY": "test-key", "MCP_SERVER_URL": server_url},
        ),
        patch.object(agent.mcp_client, "list_tools", return_value=mcp_tools) as list_tools,
        patch.object(agent, "build_gemini_tools", return_value=["fake-tools"]),
        patch.object(agent.genai, "Client", return_value=client),
        patch.object(
            agent.mcp_client,
            "call_tool",
            return_value=(
                call_tool_result
                if call_tool_result is not None
                else {"result": "tool result"}
            ),
            side_effect=call_tool_error,
        ) as call_tool,
        patch("builtins.input", side_effect=user_inputs),
        redirect_stdout(output),
    ):
        agent.main()

    return SimpleNamespace(
        client=client,
        list_tools=list_tools,
        call_tool=call_tool,
        output=output.getvalue(),
    )


def finished(function, *arguments):
    """Whether a TODO function runs past its NotImplementedError placeholder."""
    try:
        function(*arguments)
    except NotImplementedError:
        return False
    return True


def agent_loop_is_finished():
    """Probe TODO 7 without making a Gemini API request."""
    try:
        run_agent([text_response("Ready.")], ["Hello", "/exit"], mcp_tools=[])
    except NotImplementedError:
        return False
    return True


def call_tool_is_finished():
    """Probe TODO 8 without connecting to an MCP server."""
    result = SimpleNamespace(
        is_error=False,
        structured_content={"result": "ready"},
        content=[],
    )
    with (
        patch.object(async_helpers, "async_call_tool", return_value=object()),
        patch.object(async_helpers, "run_async", return_value=result),
    ):
        return finished(mcp_client.call_tool, MCP_URL, "search_emails", {})


def read_resource_is_finished():
    """Probe optional TODO 9 without connecting to an MCP server."""
    result = SimpleNamespace(contents=[SimpleNamespace(text="ready")])
    with (
        patch.object(async_helpers, "async_read_resource", return_value=object()),
        patch.object(async_helpers, "run_async", return_value=result),
    ):
        return finished(mcp_client.read_resource, MCP_URL, "resource://test")


def get_prompt_is_finished():
    """Probe optional TODO 9 without connecting to an MCP server."""
    message = SimpleNamespace(content=SimpleNamespace(text="ready"))
    result = SimpleNamespace(messages=[message])
    with (
        patch.object(async_helpers, "async_get_prompt", return_value=object()),
        patch.object(async_helpers, "run_async", return_value=result),
    ):
        return finished(mcp_client.get_prompt, MCP_URL, "test")


def require_todo(test, number, where, is_finished):
    """Fail with the location of a TODO that has not been implemented."""
    if not is_finished():
        test.fail(f"TODO {number} not done yet: {where}")


def call_mcp_client(function, async_function, arguments, async_arguments, result):
    """Call an MCP wrapper with a fake async result and check its arguments."""
    operation = object()
    with (
        patch.object(
            async_helpers, async_function, return_value=operation
        ) as async_call,
        patch.object(async_helpers, "run_async", return_value=result) as run_async,
    ):
        value = function(*arguments)

    async_call.assert_called_once_with(*async_arguments)
    run_async.assert_called_once_with(operation)
    return value


class AgentLoopTests(unittest.TestCase):
    """TODO 7: the agent loop, tested without Gemini credentials or network calls."""

    def setUp(self):
        require_todo(
            self,
            7,
            "fill in the agent loop in src/email_harness/agent.py",
            agent_loop_is_finished,
        )

    def test_final_text_is_shown_and_gemini_client_is_closed(self):
        result = run_agent(
            [text_response("I found two matching emails.")],
            ["Find the meeting emails", "/exit"],
            mcp_tools=[],
        )

        self.assertIn("Assistant: I found two matching emails.", result.output)
        self.assertTrue(result.client.closed)
        self.assertEqual(len(result.client.models.requests), 1)
        self.assertEqual(
            result.client.models.requests[0]["contents"][0],
            {"role": "user", "parts": [{"text": "Find the meeting emails"}]},
        )
        self.assertTrue(
            result.client.models.requests[0]["config"]["automatic_function_calling"][
                "disable"
            ]
        )

    def test_empty_gemini_response_is_reported(self):
        response = SimpleNamespace(candidates=[], text=None)
        result = run_agent([response], ["Try again", "/exit"])

        self.assertIn("Gemini returned no response. Try again.", result.output)
        self.assertEqual(len(result.client.models.requests), 1)

    def test_mcp_result_is_added_as_a_function_response(self):
        model_response = function_call_response(
            ("search_emails", {"query": "meeting"}, "call-1")
        )
        result = run_agent(
            [model_response, text_response("I found the meeting.")],
            ["Find the meeting", "/exit"],
            call_tool_result={"result": [{"id": 1}]},
        )

        result.call_tool.assert_called_once_with(
            MCP_URL, "search_emails", {"query": "meeting"}
        )
        second_request = result.client.models.requests[1]["contents"]
        self.assertIs(second_request[1], model_response.candidates[0].content)
        self.assertEqual(
            second_request[2],
            {
                "role": "user",
                "parts": [
                    {
                        "function_response": {
                            "name": "search_emails",
                            "response": {"result": [{"id": 1}]},
                            "id": "call-1",
                        }
                    }
                ],
            },
        )
        self.assertIn("Assistant: I found the meeting.", result.output)

    def test_multiple_calls_and_errors_are_returned_to_gemini(self):
        model_response = function_call_response(
            ("search_emails", {"query": "budget"}, "call-1"),
            ("unknown_tool", {}, "call-2"),
        )
        result = run_agent(
            [model_response, text_response("The tool call failed.")],
            ["Search for the budget", "/exit"],
            call_tool_error=RuntimeError("MCP connection failed"),
        )

        result.call_tool.assert_called_once_with(
            MCP_URL, "search_emails", {"query": "budget"}
        )
        function_responses = result.client.models.requests[1]["contents"][2]["parts"]
        self.assertEqual(
            function_responses[0]["function_response"]["response"],
            {"error": "MCP connection failed"},
        )
        self.assertEqual(
            function_responses[1]["function_response"]["response"],
            {"error": "Unknown tool: unknown_tool"},
        )

    def test_tool_round_limit_stops_repeated_calls(self):
        repeated_calls = [
            function_call_response(
                ("search_emails", {"query": "repeat"}, f"call-{number}")
            )
            for number in range(MAX_TOOL_ROUNDS + 1)
        ]
        result = run_agent(
            repeated_calls,
            ["Keep searching", "/exit"],
        )

        self.assertEqual(result.call_tool.call_count, MAX_TOOL_ROUNDS)
        self.assertLessEqual(
            len(result.client.models.requests), MAX_TOOL_ROUNDS + 1
        )


class MCPCallToolTests(unittest.TestCase):
    """TODO 8: converting MCP tool results into values the agent can use."""

    def setUp(self):
        require_todo(
            self,
            8,
            "fill in call_tool in src/email_harness/mcp_client.py",
            call_tool_is_finished,
        )

    def test_prefers_structured_content(self):
        result = SimpleNamespace(
            is_error=False,
            structured_content={"result": [{"id": 3}]},
            content=[SimpleNamespace(text="fallback text")],
        )

        value = call_mcp_client(
            mcp_client.call_tool,
            "async_call_tool",
            (MCP_URL, "search_emails", {"query": "dataset"}),
            (MCP_URL, "search_emails", {"query": "dataset"}),
            result,
        )

        self.assertEqual(value, {"result": [{"id": 3}]})

    def test_joins_text_when_structured_content_is_missing(self):
        result = SimpleNamespace(
            is_error=False,
            structured_content=None,
            content=[
                SimpleNamespace(text="First part"),
                SimpleNamespace(),
                SimpleNamespace(text="Second part"),
            ],
        )

        value = call_mcp_client(
            mcp_client.call_tool,
            "async_call_tool",
            (MCP_URL, "plain_text_tool", {}),
            (MCP_URL, "plain_text_tool", {}),
            result,
        )

        self.assertEqual(value, {"result": "First part\nSecond part"})

    def test_returns_readable_tool_errors(self):
        result = SimpleNamespace(
            is_error=True,
            structured_content=None,
            content=[
                SimpleNamespace(text="Invalid request"),
                SimpleNamespace(text="Try again"),
            ],
        )

        value = call_mcp_client(
            mcp_client.call_tool,
            "async_call_tool",
            (MCP_URL, "search_emails", {}),
            (MCP_URL, "search_emails", {}),
            result,
        )

        self.assertEqual(value, {"error": "Invalid request\nTry again"})

    def test_tool_error_without_text_has_a_fallback(self):
        result = SimpleNamespace(
            is_error=True,
            structured_content=None,
            content=[SimpleNamespace()],
        )

        value = call_mcp_client(
            mcp_client.call_tool,
            "async_call_tool",
            (MCP_URL, "search_emails", {}),
            (MCP_URL, "search_emails", {}),
            result,
        )

        self.assertEqual(value, {"error": "Tool 'search_emails' failed."})


class OptionalReadResourceTests(unittest.TestCase):
    """Optional TODO 9: reading text resources from an MCP server."""

    @classmethod
    def setUpClass(cls):
        if not read_resource_is_finished():
            raise unittest.SkipTest("Optional TODO 9 read_resource is not implemented")

    def test_joins_text_blocks(self):
        result = SimpleNamespace(
            contents=[
                SimpleNamespace(text="First part"),
                SimpleNamespace(),
                SimpleNamespace(text="Second part"),
            ]
        )

        value = call_mcp_client(
            mcp_client.read_resource,
            "async_read_resource",
            (MCP_URL, "resource://emails"),
            (MCP_URL, "resource://emails"),
            result,
        )

        self.assertEqual(value, "First part\nSecond part")

    def test_resource_without_text_raises_value_error(self):
        result = SimpleNamespace(contents=[SimpleNamespace()])

        with patch.object(async_helpers, "async_read_resource", return_value=object()):
            with patch.object(async_helpers, "run_async", return_value=result):
                with self.assertRaisesRegex(ValueError, "did not return text"):
                    mcp_client.read_resource(MCP_URL, "resource://empty")


class OptionalGetPromptTests(unittest.TestCase):
    """Optional TODO 9: getting prompts from an MCP server."""

    @classmethod
    def setUpClass(cls):
        if not get_prompt_is_finished():
            raise unittest.SkipTest("Optional TODO 9 get_prompt is not implemented")

    def test_joins_prompt_messages_and_passes_arguments(self):
        result = SimpleNamespace(
            messages=[
                SimpleNamespace(content=SimpleNamespace(text="First message")),
                SimpleNamespace(content=SimpleNamespace(text="Second message")),
            ]
        )

        value = call_mcp_client(
            mcp_client.get_prompt,
            "async_get_prompt",
            (MCP_URL, "summarize", {"topic": "budget"}),
            (MCP_URL, "summarize", {"topic": "budget"}),
            result,
        )

        self.assertEqual(value, "First message\n\nSecond message")

    def test_missing_arguments_are_passed_as_an_empty_dictionary(self):
        result = SimpleNamespace(
            messages=[SimpleNamespace(content=SimpleNamespace(text="Prompt text"))]
        )

        value = call_mcp_client(
            mcp_client.get_prompt,
            "async_get_prompt",
            (MCP_URL, "summarize"),
            (MCP_URL, "summarize", {}),
            result,
        )

        self.assertEqual(value, "Prompt text")

    def test_prompt_without_text_raises_value_error(self):
        result = SimpleNamespace(
            messages=[SimpleNamespace(content=SimpleNamespace(text=None))]
        )

        with patch.object(async_helpers, "async_get_prompt", return_value=object()):
            with patch.object(async_helpers, "run_async", return_value=result):
                with self.assertRaisesRegex(ValueError, "did not return text"):
                    mcp_client.get_prompt(MCP_URL, "empty")


if __name__ == "__main__":
    unittest.main()
