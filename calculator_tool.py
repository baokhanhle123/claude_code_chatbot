"""Calculator tool for LangChain agent that supports complex numbers."""

import re
from langchain_core.tools import StructuredTool
from langchain.agents import create_react_agent
from langchain_anthropic import ChatAnthropic


def calculator(expression: str) -> str:
    """Calculates a single mathematical expression, including complex numbers.

    Args:
        expression: Mathematical expression to evaluate. Supports:
            - Basic operations: +, -, *, /
            - Exponentiation: ** or ^
            - Complex numbers: use 'i' or 'j' for imaginary unit
            - Parentheses for grouping

    Returns:
        String representation of the calculated result.

    Examples:
        >>> calculator("(2+3i)^2")
        '(-5+12j)'
        >>> calculator("2 ** 3")
        '8'
    """
    try:
        # Normalize the expression for Python evaluation
        normalized_expr = expression.strip()

        # Replace ^ with ** for exponentiation (but not inside strings)
        normalized_expr = normalized_expr.replace('^', '**')

        # Replace 'i' with 'j' for imaginary unit in Python
        # Handle different cases:
        # 1. 3i -> 3j (number followed by i)
        normalized_expr = re.sub(r'(\d)i\b', r'\1j', normalized_expr)
        # 2. Standalone i (after operators or at start) -> 1j
        normalized_expr = re.sub(r'(^|[\+\-\*\/\(\s])(i)\b', r'\g<1>1j', normalized_expr)

        # Evaluate the expression using Python's eval
        # Using a restricted namespace for safety
        result = eval(normalized_expr, {"__builtins__": {}}, {})

        return str(result)

    except Exception as e:
        return f"Error evaluating expression: {str(e)}"


# Create the tool
calculator_tool = StructuredTool.from_function(
    func=calculator,
    name="calculator",
    description="Calculates mathematical expressions including complex numbers. "
                "Supports +, -, *, /, ** (power), and complex numbers with 'i'.",
    handle_tool_error=True
)


if __name__ == "__main__":
    # Example usage
    print("Testing calculator tool:")
    print(f"(2+3i)^2 = {calculator('(2+3i)^2')}")
    print(f"2**3 = {calculator('2**3')}")
    print(f"(1+i)*(1-i) = {calculator('(1+i)*(1-i)')}")
    print(f"5 + 3 * 2 = {calculator('5 + 3 * 2')}")
