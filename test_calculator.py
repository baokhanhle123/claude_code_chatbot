"""Test the calculator function without LangChain dependencies."""

import re


def calculator(expression: str) -> str:
    """Calculates a single mathematical expression, including complex numbers."""
    try:
        # Normalize the expression for Python evaluation
        normalized_expr = expression.strip()

        # Replace ^ with ** for exponentiation
        normalized_expr = normalized_expr.replace('^', '**')

        # Replace 'i' with 'j' for imaginary unit in Python
        # Handle different cases:
        # 1. 3i -> 3j (number followed by i)
        normalized_expr = re.sub(r'(\d)i\b', r'\1j', normalized_expr)
        # 2. Standalone i (after operators or at start) -> 1j
        normalized_expr = re.sub(r'(^|[\+\-\*\/\(\s])(i)\b', r'\g<1>1j', normalized_expr)

        # Evaluate the expression using Python's eval
        result = eval(normalized_expr, {"__builtins__": {}}, {})

        return str(result)

    except Exception as e:
        return f"Error evaluating expression: {str(e)}"


if __name__ == "__main__":
    print("Testing calculator function:")
    print("=" * 60)

    test_cases = [
        "(2+3i)^2",
        "2**3",
        "(1+i)*(1-i)",
        "5 + 3 * 2",
        "(4+3i)^2",
        "i^2",
        "2^10",
    ]

    for expr in test_cases:
        result = calculator(expr)
        print(f"{expr:20s} = {result}")

    print("\n" + "=" * 60)
    print("\nVerification for (2+3i)^2:")
    print("  (2+3i)^2 = (2+3i) * (2+3i)")
    print("           = 4 + 6i + 6i + 9i^2")
    print("           = 4 + 12i + 9(-1)")
    print("           = 4 + 12i - 9")
    print("           = -5 + 12i")
    print("           = (-5+12j) ✓")
