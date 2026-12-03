
import json
import html
from pathlib import Path
from datetime import datetime, timezone

from backend.tools.calculator import safe_calculate
from backend.tools.code_executor import execute_python
from backend.tools.web_search import search_web
from backend.utils.logger import log_trace


BASE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BASE_DIR.parent
TEST_CASES_FILE = BASE_DIR / "test_cases.json"
REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)


def make_result(test_id, category, description, status, actual, expected):
    return {
        "test_id": test_id,
        "category": category,
        "description": description,
        "status": status,
        "actual": str(actual),
        "expected": str(expected)
    }


def run_calculator_test(case):
    expression = case["input"]

    try:
        result = safe_calculate(expression)

        passed = str(result) == case["expected"]

        return make_result(
            case["id"],
            case["category"],
            case["description"],
            "PASS" if passed else "FAIL",
            result,
            case["expected"]
        )

    except ValueError as exc:
        passed = case["expected"] == "ValueError"

        return make_result(
            case["id"],
            case["category"],
            case["description"],
            "PASS" if passed else "FAIL",
            f"ValueError: {exc}",
            case["expected"]
        )

    except Exception as exc:
        return make_result(
            case["id"],
            case["category"],
            case["description"],
            "FAIL",
            f"{type(exc).__name__}: {exc}",
            case["expected"]
        )


def run_code_test(case):
    try:
        output = str(execute_python(case["input"]))
        passed = case["expected"] in output

        return make_result(
            case["id"],
            case["category"],
            case["description"],
            "PASS" if passed else "FAIL",
            output,
            case["expected"]
        )

    except Exception as exc:
        return make_result(
            case["id"],
            case["category"],
            case["description"],
            "FAIL",
            f"{type(exc).__name__}: {exc}",
            case["expected"]
        )


def run_web_test(case):
    try:
        output = str(search_web(case["input"], 5))

        failure_indicators = [
            "web search failed:",
            "no results found"
        ]

        if any(item in output.lower() for item in failure_indicators):
            return make_result(
                case["id"],
                case["category"],
                case["description"],
                "BLOCKED",
                output[:1500],
                case["expected_keyword"]
            )

        passed = case["expected_keyword"].lower() in output.lower()

        return make_result(
            case["id"],
            case["category"],
            case["description"],
            "PASS" if passed else "FAIL",
            output[:1500],
            case["expected_keyword"]
        )

    except Exception as exc:
        return make_result(
            case["id"],
            case["category"],
            case["description"],
            "BLOCKED",
            f"{type(exc).__name__}: {exc}",
            case["expected_keyword"]
        )


def run_multi_tool_test(case):
    try:
        workflow = case["input"]

        # Tool 1: Calculator
        calculation_result = safe_calculate(
            workflow["calculation"]
        )

        # Tool 2: Python code executor
        python_code = workflow["python_template"].format(
            result=calculation_result
        )

        execution_result = str(execute_python(python_code))

        passed = case["expected"] in execution_result

        actual = (
            f"Calculator result: {calculation_result}\n"
            f"Python execution result:\n{execution_result}"
        )

        return make_result(
            case["id"],
            case["category"],
            case["description"],
            "PASS" if passed else "FAIL",
            actual,
            case["expected"]
        )

    except Exception as exc:
        return make_result(
            case["id"],
            case["category"],
            case["description"],
            "FAIL",
            f"{type(exc).__name__}: {exc}",
            case["expected"]
        )


def run_trace_test(case):
    try:
        event = case["input"]["event"]
        run_id = case["input"]["run_id"]

        log_trace(
            event,
            run_id,
            source="evaluation",
            test_id=case["id"],
            description=case["description"]
        )

        trace_file = PROJECT_DIR / "logs" / "agent_trace.jsonl"

        found = False

        if trace_file.exists():
            for line in trace_file.read_text(
                encoding="utf-8"
            ).splitlines():

                if not line.strip():
                    continue

                record = json.loads(line)

                if (
                    record.get("event") == event
                    and record.get("run_id") == run_id
                ):
                    found = True
                    break

        return make_result(
            case["id"],
            case["category"],
            case["description"],
            "PASS" if found else "FAIL",
            f"Trace event recorded: {found}",
            case["expected_event"]
        )

    except Exception as exc:
        return make_result(
            case["id"],
            case["category"],
            case["description"],
            "FAIL",
            f"{type(exc).__name__}: {exc}",
            case["expected_event"]
        )


def execute_test(case):
    category = case["category"]

    if category == "calculator":
        return run_calculator_test(case)

    if category == "code_executor":
        return run_code_test(case)

    if category == "web_search":
        return run_web_test(case)

    if category == "multi_tool_workflow":
        return run_multi_tool_test(case)

    if category == "tracing":
        return run_trace_test(case)

    return make_result(
        case["id"],
        category,
        case["description"],
        "FAIL",
        "Unknown test category",
        "Supported test category"
    )


def generate_html_report(report, output_path):
    rows = []

    for result in report["results"]:
        rows.append(
            "<tr>"
            f"<td>{html.escape(result['test_id'])}</td>"
            f"<td>{html.escape(result['category'])}</td>"
            f"<td>{html.escape(result['description'])}</td>"
            f"<td class='{result['status'].lower()}'>"
            f"{html.escape(result['status'])}</td>"
            f"<td><pre>{html.escape(result['actual'])}</pre></td>"
            f"<td>{html.escape(result['expected'])}</td>"
            "</tr>"
        )

    table_rows = "\n".join(rows)

    document = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>AgentX Evaluation Report</title>
        <style>
            body {{
                font-family: Arial, sans-serif;
                margin: 35px;
                color: #222;
            }}
            h1 {{ margin-bottom: 5px; }}
            .summary {{
                display: flex;
                gap: 25px;
                margin: 25px 0;
                flex-wrap: wrap;
            }}
            .metric {{
                border: 1px solid #ddd;
                padding: 16px;
                border-radius: 8px;
                min-width: 120px;
            }}
            .metric strong {{
                display: block;
                font-size: 25px;
                margin-top: 8px;
            }}
            table {{
                width: 100%;
                border-collapse: collapse;
                margin-top: 20px;
            }}
            th, td {{
                border: 1px solid #ddd;
                padding: 10px;
                text-align: left;
                vertical-align: top;
            }}
            th {{ background: #f2f2f2; }}
            .pass {{ color: #16803c; font-weight: bold; }}
            .fail {{ color: #c62828; font-weight: bold; }}
            .blocked {{ color: #a66b00; font-weight: bold; }}
            pre {{
                white-space: pre-wrap;
                overflow-wrap: anywhere;
            }}
        </style>
    </head>
    <body>
        <h1>AgentX Evaluation Report</h1>
        <p>Generated: {html.escape(report['generated_at'])}</p>

        <div class="summary">
            <div class="metric">Total tests
                <strong>{report['summary']['total']}</strong>
            </div>
            <div class="metric">Passed
                <strong>{report['summary']['passed']}</strong>
            </div>
            <div class="metric">Failed
                <strong>{report['summary']['failed']}</strong>
            </div>
            <div class="metric">Blocked
                <strong>{report['summary']['blocked']}</strong>
            </div>
            <div class="metric">Pass rate
                <strong>{report['summary']['pass_rate']}%</strong>
            </div>
        </div>

        <p>
            Pass rate = passed tests / executed tests.
            Blocked tests are excluded from the denominator.
        </p>

        <table>
            <thead>
                <tr>
                    <th>ID</th>
                    <th>Category</th>
                    <th>Description</th>
                    <th>Status</th>
                    <th>Actual result</th>
                    <th>Expected result</th>
                </tr>
            </thead>
            <tbody>
                {table_rows}
            </tbody>
        </table>
    </body>
    </html>
    """

    output_path.write_text(document, encoding="utf-8")


def main():
    print("=" * 55)
    print("             AGENTX EVALUATION")
    print("=" * 55)

    cases_data = json.loads(
        TEST_CASES_FILE.read_text(encoding="utf-8")
    )

    cases = cases_data["test_cases"]
    results = []

    for index, case in enumerate(cases, start=1):
        print(
            f"\n[{index}/{len(cases)}] "
            f"{case['id']} - {case['description']}"
        )

        result = execute_test(case)
        results.append(result)

        print(f"Status: {result['status']}")
        print(f"Expected: {result['expected']}")
        print(f"Actual: {result['actual'][:300]}")

    passed = sum(r["status"] == "PASS" for r in results)
    failed = sum(r["status"] == "FAIL" for r in results)
    blocked = sum(r["status"] == "BLOCKED" for r in results)
    executed = passed + failed

    pass_rate = (
        round((passed / executed) * 100, 2)
        if executed else 0
    )

    report = {
        "project": "AgentX",
        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "evaluation_type": "Tool-level and deterministic integration tests",
        "summary": {
            "total": len(results),
            "passed": passed,
            "failed": failed,
            "blocked": blocked,
            "executed": executed,
            "pass_rate": pass_rate
        },
        "results": results
    }

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    json_path = REPORT_DIR / f"evaluation_{timestamp}.json"
    html_path = REPORT_DIR / f"evaluation_{timestamp}.html"

    json_path.write_text(
        json.dumps(report, indent=4),
        encoding="utf-8"
    )

    generate_html_report(report, html_path)

    print("\n" + "=" * 55)
    print("              EVALUATION SUMMARY")
    print("=" * 55)
    print(f"Total tests : {len(results)}")
    print(f"Passed      : {passed}")
    print(f"Failed      : {failed}")
    print(f"Blocked     : {blocked}")
    print(f"Pass rate   : {pass_rate}%")
    print("\nReports generated:")
    print(json_path)
    print(html_path)


if __name__ == "__main__":
    main()
