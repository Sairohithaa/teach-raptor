from retriever import retrieve_from_textbook
from web_search import search_web

def route_query(query: str, tree: dict):
    print(f"Routing query: {query}")
    textbook_result = retrieve_from_textbook(query, tree)
    web_result = search_web(query)
    return {
        "textbook": textbook_result,
        "web": web_result
    }