import asyncio
import os
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parents[2]
TIMEOUT = 90


def run_async(coro):
    loop = asyncio.ProactorEventLoop() if sys.platform == "win32" else asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        try:
            loop.run_until_complete(loop.shutdown_asyncgens())
        finally:
            loop.close()


async def _call(name, arguments):
    params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "src.mcp_server.github_server"],
        cwd=str(ROOT),
        env=dict(os.environ),
    )
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.call_tool(name, arguments=arguments)
            text = "".join(block.text for block in result.content if getattr(block, "text", None))
            if result.isError:
                raise RuntimeError(text)
            return text


def leaves(error):
    if isinstance(error, BaseExceptionGroup):
        found = []
        for item in error.exceptions:
            found.extend(leaves(item))
        return found
    return [error]


def call_tool(name, arguments=None):
    try:
        return run_async(asyncio.wait_for(_call(name, arguments or {}), TIMEOUT))
    except BaseExceptionGroup as group:
        raise RuntimeError("; ".join(str(item)[:200] for item in leaves(group))) from None
