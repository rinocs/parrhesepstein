from app.agents.vectordb import semantic_search

def search_local_database(query, page=0, size=20):
    """Cerca nel database locale ChromaDB"""
    try:
        # Paginazione base
        results = semantic_search(query, n_results=size * (page + 1))
        # Prendi solo i risultati della pagina richiesta
        start_idx = page * size
        end_idx = start_idx + size
        page_results = results[start_idx:end_idx]

        formatted_results = []
        for r in page_results:
            formatted_results.append({
                "id": r["metadata"].get("doc_id", "Unknown"),
                "title": r["title"],
                "url": r["url"],
                "file_size": r["metadata"].get("file_size", 0),
                "total_words": r["metadata"].get("total_words", 0),
                "total_chars": r["metadata"].get("total_chars", 0),
                "content_type": r["metadata"].get("content_type", "text"),
                "processed_at": r["metadata"].get("processed_at", ""),
                "dataset": "Local Uploads",
                "snippets": [r["text"][:300] + "..."],
                "description": r["text"][:500]
            })

        return {
            "query": query,
            "total": len(results), # Approssimazione
            "count": len(formatted_results),
            "results": formatted_results
        }
    except Exception as e:
        return {"error": str(e), "results": []}
