import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from langchain_core.documents import Document

from chunking import CHUNK_OVERLAP, CHUNK_SIZE, split_documents

FIXTURE = os.path.join(os.path.dirname(__file__), "fixtures", "sample_doc.txt")
PAGE_URL = "https://developer.hashicorp.com/vault/docs/concepts/lease"


def fixture_text():
    with open(FIXTURE, encoding="utf-8") as f:
        return f.read()


def fixture_doc(source=PAGE_URL, title="Lease | Vault"):
    return Document(page_content=fixture_text(), metadata={"source": source, "title": title})


def test_fixture_is_big_enough_to_split():
    assert len(fixture_text()) > CHUNK_SIZE * 2


def test_no_chunk_exceeds_the_chunk_size():
    chunks = split_documents([fixture_doc()])
    assert len(chunks) > 1
    assert all(len(c.page_content) <= CHUNK_SIZE for c in chunks)


def longest_shared_boundary(chunks):
    """Longest text a chunk's tail shares with the next chunk's head."""
    best = 0
    for a, b in zip(chunks, chunks[1:]):
        a, b = a.page_content, b.page_content
        for k in range(min(len(a), len(b)), best, -1):
            if a[-k:] == b[:k]:
                best = k
                break
    return best


def test_chunks_overlap():
    chunks = split_documents([fixture_doc()])
    # Overlap only shows up where a chunk boundary lands inside a paragraph.
    # Between paragraphs the splitter breaks on the blank line and carries
    # nothing over, so this is a per-boundary property, not a global one.
    assert longest_shared_boundary(chunks) >= 50

    with_overlap = sum(len(c.page_content) for c in chunks)
    without = sum(len(c.page_content) for c in split_documents([fixture_doc()], chunk_overlap=0))
    assert with_overlap > without


def test_chunks_cover_the_whole_page():
    joined = "\n".join(c.page_content for c in split_documents([fixture_doc()]))
    assert "Every dynamic secret Vault issues comes with a lease." in joined
    assert "let the tree do the cleanup for you." in joined


def test_every_chunk_keeps_its_source_metadata():
    chunks = split_documents([fixture_doc()])
    assert all(c.metadata["source"] == PAGE_URL for c in chunks)
    assert all(c.metadata["title"] == "Lease | Vault" for c in chunks)


def test_chunk_index_counts_per_source():
    a, b = fixture_doc(), fixture_doc(source="https://example.test/b", title="B")
    chunks = split_documents([a, b])

    from_a = [c.metadata["chunk_index"] for c in chunks if c.metadata["source"] == PAGE_URL]
    from_b = [
        c.metadata["chunk_index"]
        for c in chunks
        if c.metadata["source"] == "https://example.test/b"
    ]
    assert from_a == list(range(len(from_a)))
    assert from_b == list(range(len(from_b)))


def test_overlap_default_is_smaller_than_the_chunk_size():
    assert 0 < CHUNK_OVERLAP < CHUNK_SIZE
