from typing import TypedDict, Annotated, Sequence, Dict, List, Optional
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage, SystemMessage, BaseMessage
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from openai import OpenAI
from langgraph.graph import StateGraph, START, END, add_messages
from langchain_core.tools import tool
from langgraph.prebuilt import ToolNode
from dotenv import load_dotenv
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from pydantic import BaseModel, Field
import os
import ast
import tempfile
import subprocess
from agent import AgentState
load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
AgentState = AgentState()

# structured output classes

# reviewer agent output
class Issue(BaseModel):
    file: str
    line: str
    issue: str
    severity: str
    suggested_fix: str

class ReviewOutput(BaseModel):
    issues: List[Issue]

def reviewer_node(state: AgentState):

    diff = state["diff"]
    
    response = client.responses.parse(
        model = "gpt-4o",
        input = [
            {"role": "system", "content": "You are a senior code reviewer."},
            {"role": "user", "content":f"Review this diff:\n{diff}"},
        ],
        text_format=ReviewOutput
        # response_format = ReviewOutput
    )
    # token tracking
    usage = response.usage  
    try:
        parsed_output = response.output_parsed
        
        # parsed_output = response.output_text
    except Exception as e:
        return {
            "issues": [],
            "messages": [f"parsing failed.\n{e}"],
            "token_usage": {
                **state.get("token_usage", {}),
                "reviewer": usage.total_tokens if usage else 0
            }
        }
    return {
        "issues": [issue.dict() for issue in parsed_output.issues],
        "token_usage": {
                **state.get("token_usage", {}),
                "reviewer": {
                    "prompt_tokens": usage.input_tokens,
                    "completion_tokens": usage.output_tokens,
                    "total_tokens": usage.total_tokens
                }
            },

        # tool_calls
        "tool_calls": state.get("tool_calls", []) + ["review_analysis"],
        "trace_id": state.get("trace_id", "trace_1"),
        "execution_path": state.get("execution_path", []) + ["reviewer"]
    }


# coder agent
class CodePatch(BaseModel):
    file: str
    corrected_code: str

class CoderOutput(BaseModel):
    patches: List[CodePatch]

def coder_node(state: AgentState):
    # takes issues as the input and produces patched
    
    issues = state["issues"]
    
    response = client.responses.parse(
        model = "gpt-4o",
        input = [
            {"role": "system", "content": "You are a senior software engineer fixing code issues."},
            {"role": "user", "content": f"Resolve the following issues:\n{issues}"}
        ],
        text_format = CoderOutput
    )
    usage = response.usage
    try:
        parsed_output = response.output_parsed
    except Exception as e:
        return {
            "patched": [],
            "messages": [f"parsing failed.\n{e}"],
            "token_usage": {
                **state.get("token_usage", {}),
                "coder": usage.total_tokens if usage else 0
            },
        }
    patched_dict = {
        patch.file: patch.corrected_code for patch in parsed_output.patches
    }
    return {
        "patched_code": patched_dict,
        "token_usage": {
                **state.get("token_usage", {}),
                "coder": { "prompt_tokens": usage.input_tokens,
                    "completion_tokens": usage.output_tokens,
                    "total_tokens": usage.total_tokens
                    }
            },
        "tool_calls": state.get("tool_calls", []) + ["code_fix"],
        "trace_id": state.get("trace_id", "trace_1"),
        "execution_path": state.get("execution_path", []) + ["coder"]
    }

# tester agent
class TestResults(BaseModel):
    syntax_valid: bool
    tests_passed: bool
    errors: List[str]

# create a temporary file

def write_code_to_tempfile(code: str):
    # temp = tempfile.NamedTemporaryFile(delete=False, suffix=".py")
    with tempfile.NamedTemporaryFile(delete=False, suffix=".py") as temp:
        temp.write(code.encode())
        path = temp.name
        temp.close()
        
    return path

# python wrapper

def run_in_docker(file_path: str):
    try:
        result = subprocess.run(
            [
                "docker", "run", "--rm",
                # security flags
                "--network", "none",
                "--memory","256m",
                "--cpus","0.5",
                # mount file
                "-v", f"{file_path}:app/script.py",
                "python:3.11",
                "python", "/app/script.py"
            ],
            capture_output=True,
            text=True,
            timeout=5
        )
        return {
            "success": result.returncode == 0,
            "stdout": result.stdout,
            "stderr": result.stderr
        }
    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "stdout": "",
            "stderr": "Execution timed out"
        }

def check_syntax(code: str):
    try:
        ast.parse(code)
        return True, []
    except SyntaxError as e:
        return False, [str(e)]

def docker_tester_node(state: AgentState):
    # checking if the patched code works correctly
    patched_code = state["patched_code"]
    
    syntax_valid= True
    tests_passed= True
    all_errors= []
    tested_files = 0
    for file, code in patched_code.items():
        # syntax and safe executions check
        if not file.endswith(".py"):
            continue
        tested_files += 1

        syntax_valid, syntax_errors = check_syntax(code)
        # tests_passed, test_errors = safe_exec(code)

        all_errors.append(f"{file}: \nSyntax error: {syntax_errors}")

        # write to a file
        file_path = write_code_to_tempfile(code)
        print(file_path)
        # run in docker
        result = run_in_docker(file_path)
        if not result["success"]:
            tests_passed = False
            all_errors.append(f"{file}: \nError: {result['stderr']}")

    if tested_files == 0:
        return {
        "test_results": {
            "syntax_valid": True,
            "tests_passed": True,
            "errors": ["No executable Python files found"]
        }
    }
    else:
        return {
            "test_results" : {
                "syntax_valid": syntax_valid,
                "tests_passed": tests_passed,
                "errors": all_errors
            },
            "tool_calls": state.get("tool_calls", []) + ["docker_execution"],
            "trace_id": state.get("trace_id"),
            "execution_path": state.get("execution_path", []) + ["tester"]
        }


# supervisor agent
class SupervisorDecision(BaseModel):
    decision: str
    confidence_score: float

def supervisor_node(state: AgentState):
    test_results = state["test_results"]
    iteration_count = state.get("iteration_count", 0)

    syntax_valid = test_results["syntax_valid"]
    tests_passed = test_results["tests_passed"]

    if syntax_valid and tests_passed:
        confidence_score = 0.95
    elif syntax_valid:
        confidence_score = 0.7
    else:
        confidence_score = 0.3
    
    
    if (not syntax_valid) or (not tests_passed):
        if iteration_count > 2:
            decision = "human_review"
        else:
            decision = "coder"
    elif confidence_score < 0.75:
        decision = "human_review"
    else:
        decision = "approve"


    return {
        "decision": decision,
        "confidence_score": confidence_score,
        "tool_calls": state.get("tool_calls", []) + ["supervisor"],
        "trace_id": state.get("trace_id"),
        "execution_path": state.get("execution_path", []) + ["supervisor"],
        "iteration_count": state.get("iteration_count", 0)+1
    }

# human in the loop agent

def human_review_node(state: AgentState):
    test_results = state["test_results"]
    print("\n--- HUMAN REVIEW REQUIRED ---")
    print("Test Results:", test_results)

    human_input = input("Enter 'approve' to accept or 'fail' to send back to coder: ").strip().lower()

    if human_input in ["approve", "yes", "y"]:
        human_approval = True
    else:
        human_approval = False

    return {
        "human_approval": human_approval,
        "iteration_count": state.get("iteration_count", 0)+1,
        "trace_id": state.get("trace_id"),
        "execution_path": state.get("execution_path", []) + ["human"]
    } 