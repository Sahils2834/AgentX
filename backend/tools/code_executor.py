
import ast
import sys
import tempfile
import subprocess
import os

from langchain.tools import tool


# Allowed Python syntax
ALLOWED_NODES = {
    ast.Module,
    ast.Expr,
    ast.Assign,
    ast.AugAssign,
    ast.Name,
    ast.Load,
    ast.Store,
    ast.Constant,
    ast.BinOp,
    ast.UnaryOp,
    ast.Add,
    ast.Sub,
    ast.Mult,
    ast.Div,
    ast.FloorDiv,
    ast.Mod,
    ast.Pow,
    ast.USub,
    ast.UAdd,
    ast.Call,
    ast.Compare,
    ast.Eq,
    ast.NotEq,
    ast.Lt,
    ast.LtE,
    ast.Gt,
    ast.GtE,
    ast.If,
    ast.For,
    ast.While,
    ast.Break,
    ast.Continue,
    ast.Pass,
    ast.List,
    ast.Tuple,
    ast.Dict,
    ast.Set,
    ast.Subscript,
    ast.Slice,
    ast.IfExp,
    ast.BoolOp,
    ast.And,
    ast.Or,
    ast.Not,
    ast.FunctionDef,
    ast.arguments,
    ast.arg,
    ast.Return,
    ast.ListComp,
    ast.comprehension,
    ast.JoinedStr,
    ast.FormattedValue,
}

SAFE_BUILTINS = {
    "print": print,
    "len": len,
    "range": range,
    "sum": sum,
    "min": min,
    "max": max,
    "abs": abs,
    "round": round,
    "sorted": sorted,
    "enumerate": enumerate,
    "zip": zip,
    "int": int,
    "float": float,
    "str": str,
    "bool": bool,
    "list": list,
    "tuple": tuple,
    "dict": dict,
    "set": set,
}


def validate_code(code: str):
    """Validate code against an AST allowlist."""

    try:
        tree = ast.parse(code)

        for node in ast.walk(tree):

            if type(node) not in ALLOWED_NODES:
                raise ValueError(
                    f"Unsupported operation: {type(node).__name__}"
                )

            if isinstance(node, ast.Name):
                if node.id.startswith("_"):
                    raise ValueError("Private names are not allowed.")

                if node.id not in SAFE_BUILTINS:
                    pass

            if isinstance(node, ast.Call):
                if not isinstance(node.func, ast.Name):
                    raise ValueError(
                        "Only direct function calls are allowed."
                    )

                if node.func.id not in SAFE_BUILTINS:
                    raise ValueError(
                        f"Function not allowed: {node.func.id}"
                    )

        return tree

    except SyntaxError as error:
        raise ValueError(
            f"Syntax error: {error}"
        )


def execute_python(code: str) -> str:
    """Execute validated Python code in a separate process."""

    if not isinstance(code, str) or not code.strip():
        return "Execution error: Code cannot be empty."

    if len(code) > 4000:
        return "Execution error: Code exceeds 4000 characters."

    try:
        tree = validate_code(code)

        safe_runner = """
import ast
import contextlib
import io
import sys

SAFE_BUILTINS = {
    "print": print,
    "len": len,
    "range": range,
    "sum": sum,
    "min": min,
    "max": max,
    "abs": abs,
    "round": round,
    "sorted": sorted,
    "enumerate": enumerate,
    "zip": zip,
    "int": int,
    "float": float,
    "str": str,
    "bool": bool,
    "list": list,
    "tuple": tuple,
    "dict": dict,
    "set": set,
}

code = sys.stdin.read()
tree = ast.parse(code)

output = io.StringIO()

with contextlib.redirect_stdout(output):
    namespace = {"__builtins__": SAFE_BUILTINS}
    exec(compile(tree, "<agentx>", "exec"), namespace)

result = output.getvalue()
print(result, end="")
"""

        with tempfile.TemporaryDirectory() as temp_dir:

            result = subprocess.run(
                [sys.executable, "-I", "-c", safe_runner],
                input=code,
                capture_output=True,
                text=True,
                timeout=5,
                cwd=temp_dir
            )

        if result.returncode != 0:
            return (
                "Execution error: "
                + result.stderr[-2000:]
            )

        return (
            "Execution successful.\n"
            + (result.stdout or "Code executed without output.")
        )

    except ValueError as error:
        return f"Validation error: {error}"

    except subprocess.TimeoutExpired:
        return "Execution error: Time limit exceeded (5 seconds)."

    except Exception as error:
        return f"Execution error: {str(error)}"


@tool
def code_executor(code: str) -> str:
    """
    Execute actual Python code for calculations,
    loops, data processing, and programming tasks.

    Use this tool when actual Python execution is
    required rather than simply generating code.

    Supports a restricted subset of Python.
    Does not support imports or external packages.
    """

    return execute_python(code)
