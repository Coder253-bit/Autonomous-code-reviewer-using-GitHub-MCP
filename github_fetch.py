from utils.github_tools import fetch_pr_sync, create_comment_sync
from utils.github_parser import parse_github_url
import json
import requests
import os
from agent import AgentState

AgentState = AgentState()
def github_fetch_node(state: AgentState):

    pr_url = state["pr_url"]
    owner, repo, pull_number = parse_github_url(pr_url)
    result = fetch_pr_sync(owner, repo, pull_number)
    headers = {"Authorization": os.getenv("GITHUB_PAT")}

    result_json = json.loads(result.content[0].text)
    diff_url = result_json['diff_url']
    patch_url = result_json['patch_url']
    title = result_json["title"]
    pr_number = result_json["number"]
    # fetch diff from diff_url
    diff = requests.get(diff_url, headers).text
    
    files = []  # will add later

    return {
        "diff": diff,
        "files_changed": files,
        "title": title,
        "pr_number": pr_number,
        "tool_calls": state.get("tool_calls", []) + ["get_pull_request"],
        "trace_id": state.get("trace_id"),
        "execution_path": state.get("execution_path", []) + ["github_fetch"]
    }
    
# node for creating a comment in github after detecting and fixing issue

def github_comment_node(state: AgentState):
    pr_url = state["pr_url"]
    issues = state.get("issues",[])
    patched_code = state.get("patched_code","")

    owner, repo, pull_number = parse_github_url(pr_url)

    comment = "🤖 AI Code review\n\n"

    if issues:
        comment += "Issues found:\n"
        for issue in issues:
            comment+= f"- {issue}\n"
    else:
        comment+= "✅ No major issues found.\n"
    comment += "\n---\n"

    if patched_code:
        comment+= "Suggested fix:\n"
        comment+= "```python\n"
        comment += str(patched_code)
        comment += "\n```"

    # Call MCP create comment tool

    create_comment_sync(owner, repo, pull_number, comment)

    return {
        "tool_calls": state.get("tool_calls", []) + ["create_comment"],
        "execution_path": state.get("execution_path", []) + ["github_comment"]
    }


# def github_fetch_node():

#     pr_url = "https://github.com/octocat/Hello-World/pull/1"
#     headers = {"Authorization": os.getenv("GITHUB_PAT")}
#     owner, repo, pull_number = parse_github_url(pr_url)

#     result = fetch_pr_sync(owner, repo, pull_number)

#     result_json = json.loads(result.content[0].text)
    
#     diff_url = result_json['diff_url']
#     patch_url = result_json['patch_url']
#     title = result_json["title"]
#     pr_number = result_json["number"]
#     # fetch diff from diff_url
#     diff = requests.get(diff_url, headers).text
    
#     files = []  # will add later

#     return {
#         "diff": diff,
#         "files_changed": files,
#         "title": title,
#         "pr_number": pr_number
#     }
# print(github_fetch_node())

