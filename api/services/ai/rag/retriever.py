# ------------------------------------------------------------------------------
# Search Function
# ------------------------------------------------------------------------------

def vector_search(client, query, collection, embedding_model, limit_size=3):
    """
    Performs a vector similarity search on a specified collection using a provided embedding model.

    Args:
        client: The vector database client instance used to perform the search.
        query (str or List[str]): The query text or list of texts to be embedded and searched.
        collection (str): The name of the collection in the vector database to search against.
        embedding_model: The model used to encode the query text(s) into vector embeddings.
        limit_size (int, optional): The maximum number of search results to return. Defaults to 3.

    Returns:
        List: A list of search results retrieved from the vector database, ranked by similarity to the query.

    Raises:
        Exception: If the search operation fails or the embedding model encounters an error.
    """
    query_embedding = embedding_model.encode_texts(query)
    search_results = client.search(
        collection_name=collection,
        query_vector=query_embedding,
        limit=limit_size,
    )
    return search_results