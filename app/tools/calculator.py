import re


def calculate(expression: str):

    try:

        # Allow only safe characters
        if not re.match(r'^[0-9+\-*/().\s]+$', expression):

            return {
                "success": False,
                "error": "Unsafe or invalid mathematical expression."
            }

        # eval() is used here with a strict whitelist regex guard above.
        # In production, this would be replaced with a safe parser like asteval or sympy.
        result = eval(expression)

        return {
            "success": True,
            "result": result
        }

    except Exception as e:

        return {
            "success": False,
            "error": str(e)
        }