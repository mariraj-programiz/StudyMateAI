
def calculator(a: float, b: float, operation: str) -> float:
    """
    Perform mathematical calculations.

    Args:
        a: First number.
        b: Second number.
        operation: The operation: add, subtract, multiply or divide.
    """

    if operation == "add":
        return a + b

    elif operation == "subtract":
        return a - b

    elif operation == "multiply":
        return a * b

    elif operation == "divide":

        if b == 0:
            return "Cannot divide by zero"

        return a / b

    else:
        return "Invalid operation"
