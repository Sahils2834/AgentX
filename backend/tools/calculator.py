
import ast
import math
import operator

from langchain.tools import tool


# Supported mathematical operators
OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

# Supported mathematical functions
FUNCTIONS = {
    "sqrt": math.sqrt,
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "log": math.log,
    "log10": math.log10,
    "abs": abs,
    "round": round,
}

CONSTANTS = {
    "pi": math.pi,
    "e": math.e,
}


def evaluate_node(node):
    """Safely evaluate an approved mathematical AST node."""

    if isinstance(node, ast.Constant):
        if isinstance(node.value, bool) or not isinstance(
            node.value, (int, float)
        ):
            raise ValueError("Only numeric values are allowed.")

        return node.value

    elif isinstance(node, ast.BinOp):
        operator_type = type(node.op)

        if operator_type not in OPERATORS:
            raise ValueError("Unsupported mathematical operator.")

        left = evaluate_node(node.left)
        right = evaluate_node(node.right)

        # Prevent excessively large exponentiation
        if operator_type == ast.Pow and abs(right) > 1000:
            raise ValueError("Exponent is too large.")

        return OPERATORS[operator_type](left, right)

    elif isinstance(node, ast.UnaryOp):
        value = evaluate_node(node.operand)

        if isinstance(node.op, ast.USub):
            return -value

        if isinstance(node.op, ast.UAdd):
            return value

        raise ValueError("Unsupported unary operator.")

    elif isinstance(node, ast.Name):
        if node.id in CONSTANTS:
            return CONSTANTS[node.id]

        raise ValueError(f"Unknown constant: {node.id}")

    elif isinstance(node, ast.Call):
        if not isinstance(node.func, ast.Name):
            raise ValueError("Invalid function call.")

        function_name = node.func.id

        if function_name not in FUNCTIONS:
            raise ValueError(f"Unsupported function: {function_name}")

        if node.keywords:
            raise ValueError("Keyword arguments are not allowed.")

        arguments = [
            evaluate_node(argument)
            for argument in node.args
        ]

        return FUNCTIONS[function_name](*arguments)

    else:
        raise ValueError("Invalid mathematical expression.")


def safe_calculate(expression: str):
    """Perform safe mathematical calculations."""

    if not isinstance(expression, str):
        raise ValueError("Expression must be a string.")

    if not expression.strip():
        raise ValueError("Expression cannot be empty.")

    if len(expression) > 200:
        raise ValueError("Expression is too long.")

    try:
        tree = ast.parse(expression, mode="eval")

        result = evaluate_node(tree.body)

        if isinstance(result, float) and not math.isfinite(result):
            raise ValueError("Result is not finite.")

        return result

    except ZeroDivisionError:
        raise ValueError("Cannot divide by zero.")

    except (SyntaxError, OverflowError, TypeError) as error:
        raise ValueError(f"Calculation failed: {error}")


@tool
def calculator(expression: str) -> str:
    """
    Perform accurate mathematical calculations.

    Use this tool for arithmetic, large numbers, percentages,
    powers, square roots, trigonometry and logarithms.

    Input must be a valid mathematical expression.

    Examples:
    987654 * 876543
    (15000 * 18) / 100
    sqrt(144)
    2 ** 10
    """

    try:
        result = safe_calculate(expression)

        return f"Calculation: {expression}\nResult: {result}"

    except Exception as error:
        return f"Calculator error: {error}"
