"""Split loaded doc pages into the chunks that get embedded.

Kept in its own module, free of API keys and network calls, so the chunking
can be unit tested the same way `citations.py` is. `ingest.py` is the only
caller.
"""

from langchain_text_splitters import RecursiveCharacterTextSplitter

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200


def split_documents(documents, chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP):
    """Chunk pages, carrying each page's metadata onto its chunks.

    Metadata matters downstream: `citations.py` builds the Sources footer from
    the `source` a chunk carries, so anything dropped here is a citation that
    can't be rendered later. Each chunk also gets a `chunk_index` — its
    position within its own source page — which makes retrieval results
    readable when debugging.
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size, chunk_overlap=chunk_overlap
    )
    chunks = splitter.split_documents(documents)

    counts = {}
    for chunk in chunks:
        source = (chunk.metadata or {}).get("source")
        index = counts.get(source, 0)
        chunk.metadata["chunk_index"] = index
        counts[source] = index + 1
    return chunks
