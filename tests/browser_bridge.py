"""File transport for the managed Playwright browser when localhost bind is blocked."""
import asyncio
import base64
import json
import sys
from pathlib import Path

from app.config import Settings
from app.main import create_app
from tests.asgi import client_for, run


async def serve(directory):
    app = create_app(Settings(database_url=f"sqlite:///{directory / 'browser-test.sqlite3'}",
                              public_origin="https://nexora.local"))
    last = None
    with (directory / "bridge-ready").open("w") as ready:
        async with app.router.lifespan_context(app), client_for(app) as client:
            ready.write("ready")
            ready.flush()
            while True:
                try:
                    snapshot = json.loads((directory / "bridge-request.json").read_text())
                    value = next(item["value"] for origin in snapshot["origins"] for item in origin["localStorage"] if item["name"] == "nexora-test-request")
                    request = json.loads(value)
                except (OSError, ValueError, StopIteration):
                    await asyncio.sleep(.025)
                    continue
                if request["id"] == last:
                    await asyncio.sleep(.025)
                    continue
                last = request["id"]
                response = await client.request(request["method"], request["path"], headers=request["headers"],
                                                content=base64.b64decode(request["body"]))
                temporary = directory / "bridge-response.tmp"
                temporary.write_text(json.dumps({"id": last, "status": response.status_code,
                                                  "body": base64.b64encode(response.content).decode(), "headers": dict(response.headers),
                                                  "text": response.text if "json" in response.headers.get("content-type", "") else None}))
                temporary.replace(directory / "bridge-response.json")


if __name__ == "__main__":
    run(serve(Path(sys.argv[1]).resolve()))
