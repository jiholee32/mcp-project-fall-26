"""Async MCP calls, kept separate from the synchronous agent loop."""

import asyncio
from mcp import Client


def run_async(coroutine):
    return asyncio.run(coroutine)


async def async_list_tools(server_url):
    async with Client(server_url) as client:
        return await client.list_tools()


async def async_call_tool(server_url, tool_name, arguments):
    async with Client(server_url) as client:
        return await client.call_tool(tool_name, arguments)


async def async_read_resource(server_url, resource_uri):
    async with Client(server_url) as client:
        return await client.read_resource(resource_uri)


async def async_get_prompt(server_url, prompt_name, arguments):
    async with Client(server_url) as client:
        return await client.get_prompt(prompt_name, arguments)
