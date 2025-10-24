def get_document_index_cache_key(document_id: str):
    return "document_{}_indexing".format(document_id)


def get_document_qa_index_cache_key(document_id: str):
    return "document_qa_{}_indexing".format(document_id)


def get_document_chunk_index_cache_key(chunk_id: str):
    return "document_chunk_{}_indexing".format(chunk_id)
