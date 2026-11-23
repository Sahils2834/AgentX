
from backend.tools.calculator import calculator
from backend.tools.web_search import web_search
from backend.tools.code_executor import code_executor


def test_calculator_tool():
    result = calculator.invoke({"expression": "25 * 4"})
    assert "100" in str(result)


def test_web_search_empty_query():
    result = web_search.invoke({"query": ""})
    assert "error" in str(result).lower()


def test_code_executor():
    result = code_executor.invoke({
        "code": "print(10 + 20)"
    })
    assert "30" in str(result)


def test_code_executor_empty_input():
    result = code_executor.invoke({"code": ""})
    assert "error" in str(result).lower()
