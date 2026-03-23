from graph import app
from utils.formatter import format_result

def run_autonomous_code_reviewer():
    state = {
        "pr_url": "https://github.com/octocat/Hello-World/pull/1",
        "iteration_count": 0,
        "tool_calls": [],
        "execution_path": []
    }

    result = app.invoke(state)
    format_result(result)
    # print("\nFINAL RESULT:\n")
    


if __name__ == "__main__":
    run_autonomous_code_reviewer() 