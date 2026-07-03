import requests

def search_web(query: str):
    print(f"Searching web for: {query}")

    url = "https://api.duckduckgo.com/"
    params = {
        "q": query,
        "format": "json",
        "no_html": 1,
        "skip_disambig": 1
    }

    response = requests.get(url, params=params)
    data = response.json()

    results = []

    if data.get("Abstract"):
        results.append(data["Abstract"])

    for topic in data.get("RelatedTopics", [])[:3]:
        if isinstance(topic, dict) and topic.get("Text"):
            results.append(topic["Text"])

    web_content = "\n\n".join(results) if results else "No additional info found."

    return {
        "source": "web",
        "content": web_content
    }