from singleton import singleton

def updateData():
    """
    This endpoint updates the Knowledge base with the latest MC Help page.
    """
    url = 'https://www.soti.net/mc/help/v2025.1/en/start.html'
    singleton.rag.vstoreConnection.fetch_all_links(url)
    return {'message': "Updated VectorStore"}, 200
