# 🤖 Autonomous Code Review & Fix Agent

An end-to-end **multi-agent AI system** that automatically reviews GitHub pull requests, suggests fixes, validates code, and simulates real-world developer workflows.

---

## Overview

This project implements an **agentic AI pipeline** using a multi-agent architecture to:

* Analyze pull requests (PRs)
* Suggest code fixes
* Validate code via sandboxed execution
* Make intelligent decisions using a supervisor agent
* Iterate with human-in-the-loop when needed

Built using modern LLM + orchestration tools, this system mimics how real engineering teams review and improve code.

---

## Architecture

```mermaid
graph TD
    A[GitHub PR URL] --> B[GitHub Fetch Node]
    B --> C[Reviewer Agent]
    C --> D[Coder Agent]
    D --> E[Tester Agent (Docker Sandbox)]
    E --> F[Supervisor Agent]

    F -->|Needs Fix| D
    F -->|Low Confidence| G[Human Review]
    G -->|Approve| H[End]
    G -->|Reject| D
    F -->|Approve| H[End]
```

---

## Agents

### Reviewer Agent

* Analyzes PR diffs
* Identifies bugs, inefficiencies, and code smells
* Outputs structured issues using Pydantic

### 🛠 Coder Agent

* Takes identified issues
* Generates corrected code
* Produces structured patch outputs

### Tester Agent

* Validates only executable `.py` files
* Performs:

  * Syntax checking (`ast`)
  * Docker-based sandbox execution
* Prevents execution of non-code files (e.g., README)

### Supervisor Agent

* Decides next step:

  * Re-run coder
  * Trigger human review
  * Approve result
* Assigns confidence score
* Controls iteration loop

### 👤 Human-in-the-Loop

* Intervenes when:

  * Confidence is low
  * Iterations exceed threshold
* Can approve or reject system output

---

## 🔌 MCP Integration (GitHub)

* Uses **Model Context Protocol (MCP)** for GitHub interaction
* Fetches PR metadata via:

  * `get_pull_request`
* Extracts:

  * `diff_url`
  * `patch_url`
* Retrieves actual code diff using GitHub APIs

> ⚠️ Write operations (e.g., commenting) require repo ownership or collaborator access.

---

## 🧪 Execution & Sandbox

* Code execution handled via **Docker containers**
* Ensures:

  * Isolation
  * Safety
  * No host system risk

---

## 📊 Evaluation & Monitoring

* Tracks:

  * `execution_path`
  * `tool_calls`
  * `iteration_count`
  * `confidence_score`
* Designed for integration with tools like LangSmith (future scope)

---

## CLI Output (Rich)

Uses the **Rich** library for:

* Colored logs
* Tables for issues
* Syntax-highlighted code
* Clean execution trace

---

## 📁 Project Structure

```
autonomous_code_reviewer/
│
├── agent.py
├── nodes.py
├── github_fetch.py
│
├── utils/
│   ├── github_tools.py
│   ├── github_parser.py
│   └── formatter.py
│
├── graph.py
│   
└── main.py
```

---

### 4️⃣ Setup Environment Variables

Create a `.env` file:

```env
OPENAI_API_KEY=your_openai_key
GITHUB_PAT=your_github_token
```

---

### 5️⃣ Run Docker

Make sure Docker Desktop is installed and running:

```bash
docker --version
```

---

### 6️⃣ Run the Project

```bash
python main.py
```

---

## 🧪 Example Input

```python
state = {
    "pr_url": "https://github.com/octocat/Hello-World/pull/1"
}
```

---

## 📈 Future Enhancements

* GitHub PR auto-creation (fix commits)
* Inline PR comments per file/line
* Gradio UI for interactive demo
* LangSmith integration for evaluation
* Multi-language support (JS, JSON, etc.)
* Smarter test generation

---

## Key Learnings

* Handling real-world PR data (non-code files, mixed formats)
* Safe code execution using Docker
* MCP-based tool integration challenges
* Multi-agent orchestration with LangGraph
* Structured LLM outputs using Pydantic BaseModel

---

## Contact

Feel free to reach out for questions or collaboration!

---
