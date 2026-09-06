import math
import re
from collections import Counter
from dataclasses import dataclass

from langchain_core.documents import Document


TOKEN_PATTERN = re.compile(r"[A-Za-z0-9]+(?:[._/-][A-Za-z0-9]+)*")


@dataclass
class RetrievedChunk:
    document: Document
    vector_score: float | None = None
    bm25_score: float = 0.0
    rerank_score: float = 0.0


def _tokens(text: str):
    return [token.lower() for token in TOKEN_PATTERN.findall(text)]


def _matches_sources(metadata, source_files):
    if not source_files:
        return True
    source_name = metadata.get("source_name", "")
    if not source_name:
        source_name = metadata.get("source", "").replace("\\", "/").rsplit("/", 1)[-1]
    return source_name in source_files


def _document_key(document):
    metadata = document.metadata
    return (
        document.page_content,
        metadata.get("source_name", metadata.get("source", "")),
        metadata.get("page", ""),
        metadata.get("id", ""),
    )


def _bm25_scores(query, documents):
    query_tokens = _tokens(query)
    tokenized_documents = [_tokens(document.page_content) for document in documents]
    document_count = len(tokenized_documents)
    if not query_tokens or not document_count:
        return [0.0] * document_count

    document_frequency = Counter()
    for tokens in tokenized_documents:
        document_frequency.update(set(tokens))

    average_length = sum(map(len, tokenized_documents)) / document_count or 1
    scores = []
    k1 = 1.5
    b = 0.75
    for tokens in tokenized_documents:
        frequencies = Counter(tokens)
        score = 0.0
        for term in query_tokens:
            if term not in frequencies:
                continue
            frequency = frequencies[term]
            idf = math.log(1 + (document_count - document_frequency[term] + 0.5) /
                           (document_frequency[term] + 0.5))
            length_factor = 1 - b + b * len(tokens) / average_length
            score += idf * (frequency * (k1 + 1)) / (frequency + k1 * length_factor)
        scores.append(score)
    return scores


def _normalise(values):
    maximum = max(values, default=0.0)
    if maximum <= 0:
        return [0.0] * len(values)
    return [value / maximum for value in values]


def retrieve_hybrid(db, query, source_files=None, candidate_k=15, final_k=5):
    vector_results = db.similarity_search_with_score(query, k=candidate_k)
    vector_results = [
        (document, score)
        for document, score in vector_results
        if _matches_sources(document.metadata, source_files)
    ]

    collection = db.get(include=["documents", "metadatas"])
    corpus_documents = [
        Document(page_content=text, metadata=metadata or {})
        for text, metadata in zip(collection.get("documents", []), collection.get("metadatas", []))
        if _matches_sources(metadata or {}, source_files)
    ]
    bm25_values = _bm25_scores(query, corpus_documents)
    bm25_by_key = {
        _document_key(document): score
        for document, score in zip(corpus_documents, bm25_values)
    }

    candidates = {}
    for document, vector_score in vector_results:
        key = _document_key(document)
        candidates[key] = RetrievedChunk(document, vector_score, bm25_by_key.get(key, 0.0))

    ranked_bm25 = sorted(
        zip(corpus_documents, bm25_values),
        key=lambda item: item[1],
        reverse=True,
    )[:candidate_k]
    for document, bm25_score in ranked_bm25:
        key = _document_key(document)
        if key not in candidates:
            candidates[key] = RetrievedChunk(document, None, bm25_score)

    candidate_list = list(candidates.values())
    vector_values = [
        1 / (1 + item.vector_score) if item.vector_score is not None else 0.0
        for item in candidate_list
    ]
    vector_values = _normalise(vector_values)
    bm25_values = _normalise([item.bm25_score for item in candidate_list])

    for item, vector_value, bm25_value in zip(candidate_list, vector_values, bm25_values):
        item.rerank_score = 0.45 * vector_value + 0.55 * bm25_value

    candidate_list.sort(key=lambda item: item.rerank_score, reverse=True)
    return candidate_list[:final_k]
