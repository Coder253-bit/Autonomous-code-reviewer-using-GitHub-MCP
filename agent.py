from typing import TypedDict, Annotated, Sequence, Dict, List, Optional
from langchain_core.messages import BaseMessage
from langgraph.graph import add_messages


class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]  # conversation memory

    # input
    pr_url: str
    repo_name: str

    # code data
    diff: str
    files_changed = List[str]
    language: str
    title: str
    pr_number: int

    # to keep a track of the steps
    execution_path: List[str]

    # reviewer output
    issues: List[Dict]

    # coder output
    patched_code: Dict[str, str]

    # tester output
    test_results: Dict

    # supervisor decision
    decision: str

    # HITL
    human_approval: bool

    # to prevent infinite loop of coder
    iteration_count: int
    
    # observability, governance, evaluation hooks
    confidence_score: float
    tool_calls: List[str]
    token_usage: Dict
    trace_id: str  # this connects to Langsmith for tracing full execution, debugging agent chains, visualizing workflows
    evaluation_score: float
     
