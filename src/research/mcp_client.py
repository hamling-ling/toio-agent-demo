#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Simple MCP Client for testing toio-mcp server
"""

import asyncio
import sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

TEST_DEVICE_ID = "CA:70:C5:8A:83:E3"

async def main():
    server_params = StdioServerParameters(
        command="uv",
        args=["--directory", "../../vendor/toio-mcp", "run", "server.py"],
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # List available tools
            tools = await session.list_tools()
            print("Available tools:", flush=True)
            for tool in tools.tools:
                print(f"  - {tool.name}", flush=True)

            print("\n--- Calling connect_cube ---", flush=True)
            try:
                result = await session.call_tool(
                    "connect_cube",
                    arguments={"device_id": TEST_DEVICE_ID}
                )
                print(f"connect_cube Result: {result}", flush=True)

                # Try calling another tool after connect
                print("\n--- Calling play_sound_effect ---", flush=True)
                sound_result = await session.call_tool(
                    "play_sound_effect",
                    arguments={"cube_id": "cube_1", "sound_id": 2, "volume": 180}
                )
                print(f"play_sound_effect Result: {sound_result}", flush=True)

            except Exception as e:
                print(f"Error: {e}", flush=True)

            print("\n--- Done ---", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
