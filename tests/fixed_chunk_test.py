from pydantic import BaseModel


class ChunkContent(BaseModel):
    retrieval_content: str
    expand_content: str = ""
    keywords: list[str] = []


def _chunk(*, page_content: str, length: int, overlap_length: int) -> list[ChunkContent]:
    chunk_content_list = []
    max_len = len(page_content)
    start_index = 0
    end_index = start_index + length
    sub_content = page_content[start_index:end_index]
    chunk_content_list.append(
        ChunkContent(retrieval_content=sub_content)
    )
    while len(sub_content) == length:
        start_index = start_index + (length - overlap_length)
        end_index = start_index + length
        if end_index > max_len:
            end_index = max_len
        sub_content = page_content[start_index:end_index]
        chunk_content_list.append(
            ChunkContent(retrieval_content=sub_content)
        )
    return chunk_content_list


if __name__ == "__main__":
    chunks = _chunk(page_content="<html><body><h1><UNK></h1></body></", length=10, overlap_length=5)
    print(
        chunks
    )
