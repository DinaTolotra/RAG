from pydantic import BaseModel

from .answer import MinimalSearchResults
from .answer import MinimalAnswer


class StudentSearchResults(BaseModel):
    search_results: list[MinimalSearchResults]
    k: int


class StudentSearchResultsAndAnswer(BaseModel):
    search_results: list[MinimalAnswer]
    k: int
