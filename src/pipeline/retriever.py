from src.model import ExtendedSource

import bm25s
import Stemmer


class Retriever:
    def __init__(self, chunk_list: list[ExtendedSource]):
        chunk_list_str = [chunk.content for chunk in chunk_list]
        self._stemmer = Stemmer.Stemmer("english")
        self._chunk_list = chunk_list
        self._corpus_token = bm25s.tokenize(chunk_list_str, stemmer=self._stemmer)
        self._retrivier = bm25s.BM25(corpus=chunk_list_str)
        self._retrivier.index(self._corpus_token)

    def retrieve(self, query: str, k: int) -> list[str]:
        query_token = bm25s.tokenize(query, stemmer=self._stemmer)
        results, scores = self._retrivier.retrieve(query_token, k=k)
        return [chunk for chunk in results[0]]
