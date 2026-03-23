from rich import print
from rich.panel import Panel
from rich.table import Table
from rich.syntax import Syntax

def format_result(state: dict):

    print("\n")
    print(Panel("🤖 AI CODE REVIEW RESULT", style="bold cyan"))

    # 🔹 PR URL
    pr_url = state.get("pr_url", "N/A")
    print(f"[bold yellow]📌 PR URL:[/bold yellow] {pr_url}")

    # 🔹 Issues Table
    issues = state.get("issues", [])
    print("\n[bold cyan]🔍 Issues Found:[/bold cyan]")

    if issues:
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("No.")
        table.add_column("Issue")

        for i, issue in enumerate(issues, 1):
            table.add_row(str(i), str(issue))

        print(table)
    else:
        print("[green]✅ No issues found[/green]")

    # 🔹 Patched Code
    patched_code = state.get("patched_code", {})
    if patched_code:
        print("\n[bold cyan]🛠 Suggested Fix:[/bold cyan]")

        for file, code in patched_code.items():
            print(f"\n[bold yellow]📄 File:[/bold yellow] {file}")

            syntax = Syntax(code, "python", theme="monokai", line_numbers=True)
            print(syntax)

    # 🔹 Test Results
    test_results = state.get("test_results", {})
    if test_results:
        print("\n[bold cyan]🧪 Test Results:[/bold cyan]")

        syntax_valid = test_results.get("syntax_valid")
        tests_passed = test_results.get("tests_passed")

        print(f"✔ Syntax Valid: [green]{syntax_valid}[/green]")
        print(f"✔ Tests Passed: [green]{tests_passed}[/green]")

        errors = test_results.get("errors", [])
        if errors:
            print("[bold red]❌ Errors:[/bold red]")
            for err in errors:
                print(f"[red]- {err}[/red]")

    # 🔹 Confidence Score
    if "confidence_score" in state:
        print(f"\n[bold cyan]📊 Confidence Score:[/bold cyan] {state['confidence_score']}")

    # 🔹 Execution Path
    path = state.get("execution_path", [])
    if path:
        print("\n[bold cyan]🔁 Execution Path:[/bold cyan]")
        print("[white]" + " → ".join(path) + "[/white]")

    # 🔹 Tool Calls
    tools = state.get("tool_calls", [])
    if tools:
        print("\n[bold cyan]🛠 Tools Used:[/bold cyan]")
        print("[white]" + ", ".join(tools) + "[/white]")

    print("\n" + "="*60 + "\n")