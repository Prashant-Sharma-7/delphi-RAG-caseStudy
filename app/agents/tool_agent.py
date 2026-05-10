import json
from app.models.llm import generate_response
from app.tools.calculator import calculate
from app.tools.web_search import mock_web_search

def handle_tool_query(query: str):
    prompt = f"""
    You are a precise tool-calling agent.

    You have access to two tools:

    1. Calculator
    Use ONLY valid mathematical expressions.
    Convert natural language math into proper mathematical syntax.

    Examples:
    - "what is 5 plus 10" → "5 + 10"
    - "square of 9" → "9 ** 2"
    - "12 plus square of 9" → "12 + (9 ** 2)"
    - "100 divided by 4" → "100 / 4"

    2. WebSearch
    Use for:
    - current events
    - weather
    - latest news
    - live information

    You MUST output ONLY valid JSON.

    Format:
    {{"tool": "Calculator", "input": "5 + 10"}}

    OR

    {{"tool": "WebSearch", "input": "latest AI news"}}

    User Query: {query}
    """
    
    raw_response = generate_response(prompt).strip()
    
    # Clean up potential markdown formatting from open-source LLMs
    if raw_response.startswith("```json"):
        raw_response = raw_response[7:-3].strip()
    elif raw_response.startswith("```"):
        raw_response = raw_response[3:-3].strip()
        
    try:
        # Parse the structured JSON output
        decision = json.loads(raw_response)
        tool_name = decision.get("tool")
        tool_input = decision.get("input")
        
        # Execute the chosen tool
        if tool_name == "Calculator":
            result = calculate(tool_input)
        elif tool_name == "WebSearch":
            result = mock_web_search(tool_input)
        else:
            result = {"error": "Tool not recognized by the system."}
            
        return {
            "tool_used": tool_name,
            "input": tool_input,
            "output": result.get("result", result.get("error"))
        }
        
    except json.JSONDecodeError:
        return {
            "tool_used": "None",
            "input": query,
            "output": "Tool parsing failed"
        }