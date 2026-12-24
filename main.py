from typing import TypedDict
from uuid import uuid4
from langchain_ollama import ChatOllama
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.sqlite import SqliteSaver

coder = ChatOllama(
    model="qwen3:b",
    temperature=0
)

reviewer = ChatOllama(
    model="llama3.2:latest",
    temperature=0
)


class AgentState(TypedDict):
    task: str
    code: str
    feedback: str
    approved: bool
    reviewed: bool
    attempts: int
    next_step: str


def developer_node(state):
    print("\n[Developer] Generating code...")

    response = coder.invoke(
        f"Write Python code for: {state['task']}\n"
        f"Previous code: {state['code']}\n"
        f"Reviewer feedback: {state['feedback']}\n"
        "Return Python code only."
    )

    return {
        "code": response.content,
        "attempts": state["attempts"] + 1,
        "reviewed": False,
        "approved": False
    }


def reviewer_node(state):
    print("\n[Reviewer] Reviewing code...")

    response = reviewer.invoke(
        f"Task: {state['task']}\n"
        f"Code: {state['code']}\n"
        "Review this code. Start your answer with "
        "APPROVED or REJECTED, followed by feedback."
    )

    feedback = response.content.strip()
    approved = feedback.upper().startswith("APPROVED")

    print(feedback)

    return {
        "feedback": feedback,
        "approved": approved,
        "reviewed": True
    }


def supervisor_node(state):
    if not state["code"]:
        next_step = "Developer"
    elif not state["reviewed"]:
        next_step = "Reviewer"
    elif state["approved"]:
        next_step = "FINISH"
    elif state["attempts"] >= 3:
        next_step = "FINISH"
    else:
        next_step = "Developer"

    print(f"[Supervisor] Next step: {next_step}")

    return {"next_step": next_step}


workflow = StateGraph(AgentState)

workflow.add_node("Supervisor", supervisor_node)
workflow.add_node("Developer", developer_node)
workflow.add_node("Reviewer", reviewer_node)

workflow.add_edge(START, "Supervisor")

workflow.add_conditional_edges(
    "Supervisor",
    lambda state: state["next_step"],
    {
        "Developer": "Developer",
        "Reviewer": "Reviewer",
        "FINISH": END
    }
)

workflow.add_edge("Developer", "Supervisor")
workflow.add_edge("Reviewer", "Supervisor")


with SqliteSaver.from_conn_string("memory.db") as memory:

    graph = workflow.compile(checkpointer=memory)

    config = {
        "configurable": {
            "thread_id": str(uuid4())
        }
    }

    task = input("Enter your coding task: ")

    result = graph.invoke(
        {
            "task": task,
            "code": "",
            "feedback": "",
            "approved": False,
            "reviewed": False,
            "attempts": 0,
            "next_step": ""
        },
        config=config
    )

    print("\n===== FINAL CODE =====")
    print(result["code"])

    print("\nApproved:", result["approved"])
    print("Attempts:", result["attempts"])