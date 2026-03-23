from nodes import *
from langgraph.graph import StateGraph, END, START
from agent import AgentState
from github_fetch import github_fetch_node, github_comment_node

graph = StateGraph(AgentState)

# adding nodes

graph.add_node("github_fetch", github_fetch_node)
# graph.add_node("github_comment", github_comment_node)
graph.add_node("reviewer", reviewer_node)
graph.add_node("coder", coder_node)
graph.add_node("tester",docker_tester_node)
graph.add_node("supervisor", supervisor_node)
graph.add_node("human", human_review_node)


# adding edges
graph.add_edge(START, "github_fetch")
graph.add_edge("github_fetch", "reviewer")
graph.add_edge("reviewer", "coder")
graph.add_edge("coder", "tester")
graph.add_edge("tester","supervisor")

graph.add_conditional_edges(
    "supervisor",
    lambda state: state["decision"],
    {
    "coder": "coder",
    "human_review": "human",
    "approve": END
    }
)


# Human loop
graph.add_conditional_edges(
    "human",
    lambda state: state["human_approval"],
    {
        True: END,
        False: "coder"
    }
)

app = graph.compile()
