import asyncio
import os
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from dotenv import load_dotenv
load_dotenv()

async def fetch_pull_request(owner, repo, pull_number):
    server_params = StdioServerParameters(
        command="mcp-server-github",
        env={"GITHUB_TOKEN": os.getenv("GITHUB_PAT")}
    )
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            result = await session.call_tool(
                "get_pull_request",
                # "list_pull_requests",
                {
                    "owner": owner,
                    "repo": repo,
                    "pull_number": pull_number
                }
            )
            return result

def fetch_pr_sync(owner, repo, pull_number):
    return asyncio.run(fetch_pull_request(owner, repo, pull_number))

# tool for creating a comment

async def create_comment_mcp(owner, repo, pull_number, body):
    server_params = StdioServerParameters(
        command="mcp-server-github",
        env={**os.environ, 
        "GITHUB_TOKEN": os.getenv("GITHUB_PAT")}
    )
    async with stdio_client(server_params) as (read,write):
        async with ClientSession(read, write) as session:
            # tools = await session.list_tools()
            # print("Tools\n",tools)
            result = await session.call_tool(
                # "create_comment",
                "add_issue_comment",
                {
                    "owner": owner,
                    "repo": repo,
                    "issue_number": pull_number,
                    "body": body
                }
            )
            
            return result


def create_comment_sync(owner, repo, pull_number, body):
    return asyncio.run(create_comment_mcp(owner, repo, pull_number, body))
