def mock_web_search(query: str):
    
    query_lower = query.lower()

    # Mocked database
    mock_database = {
        "weather": "Today's weather is sunny with a temperature of 30°C.",

        "ai":"Recent AI trends include multi-agent systems, RAG pipelines, and open-source LLMs.",

        "news": "Latest tech news: AI-powered developer tools are rapidly growing.",

        "sports": "Latest sports update: Football leagues are entering their final stages."
    }
    
    for keyword, response in mock_database.items():

        if keyword in query_lower:

            return {
                "success": True,
                "result": response
            }

    return {
        "success": True,
        "result":
            f"Mock web search completed for query: '{query}'."
    }