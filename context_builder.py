def build_context(retrieved: dict) -> str:
    textbook = retrieved.get("textbook", {}).get("content", "")
    web = retrieved.get("web", {}).get("content", "")

    context = f"""
=== FROM TEXTBOOK ===
{textbook}

=== RELATED INFO FROM OUTSIDE SOURCES ===
{web}
"""
    return context.strip()