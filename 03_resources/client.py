import asyncio
from pathlib import Path

from fastmcp import Client


async def main():
    client = Client(Path(__file__).parent / "server.py")

    async with client:
        # List all available resources
        resources = await client.list_resources()
        print("Available Resources:")
        for resource in resources:
            print(f"- {resource.uri}")

        # List all available resources templates
        print("\nAvailable Resource Templates:")
        resource_templates = await client.list_resource_templates()
        for resource_template in resource_templates:
            print(f"- {resource_template.uriTemplate}")

        # Read a static resource
        print("\nStatic Resource:")
        response = await client.read_resource("docs://getting-started")
        print(response[0].text)

        # Read a dynamic resource
        print("\nDynamic Resource:")
        response = await client.read_resource("status://server")
        print(response[0].text)

        # Read a resource template
        print("\nTemplate Resource:")
        response = await client.read_resource("user://Nickel")
        print(response[0].text)


if __name__ == "__main__":
    asyncio.run(main())