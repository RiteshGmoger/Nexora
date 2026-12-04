"""ASGI helpers for tests that run without listening sockets."""
import asyncio
import selectors
from contextlib import asynccontextmanager

import httpx


class PollingSelector(selectors.DefaultSelector):
    """Keep worker completion observable in shells that disallow socket send."""

    def select(self, timeout=None):
        return super().select(0.01 if timeout is None else min(timeout, 0.01))


def run(coroutine):
    with asyncio.Runner(loop_factory=lambda: asyncio.SelectorEventLoop(PollingSelector())) as runner:
        return runner.run(coroutine)


@asynccontextmanager
async def client_for(app):
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://testserver") as client:
        yield client
