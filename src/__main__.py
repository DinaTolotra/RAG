from pydantic import Field, validate_call
from pydantic import ValidationError
from fire import Fire

from typing import Annotated
from pathlib import Path

from .pipeline import Indexer
from .pipeline import Retriever


max_chunk_size_type = Annotated[int, Field(ge=1)]
query_type = Annotated[str, Field(min_length=1)]
k_type = Annotated[int, Field(ge=1)]
dataset_path_type = Annotated[Path, Field()]
save_directory_type = Annotated[Path, Field()]
results_path_type = Annotated[Path, Field()]


class Main:
    def __init__(self):
        pass

    @validate_call
    def index(self, max_chunk_size: max_chunk_size_type) -> None:
        indexer = Indexer(max_chunk_size)
        chunk_list = indexer.chunk_md_file()
        retriever = Retriever(chunk_list)
        result = retriever.retrieve("What is VLLM?", 3)
        print(result[0])

    @validate_call
    def search(self, query: query_type, k: k_type) -> None:
        print(f"searching with query={query}, k={k}")

    @validate_call
    def search_dataset(
        self, dataset_path: dataset_path_type,
        k: k_type, save_directory: save_directory_type
        ) -> None:
        print(
            f"searching with dataset_path={dataset_path}, k={k}"
            f", save_directory={save_directory}"
        )

    @validate_call
    def evaluate(
        self,
        student_search_results_path: results_path_type,
        dataset_path: dataset_path_type
        ) -> None:
        print(
            "searching with student_search_results_path="
            f"{student_search_results_path}"
            f", dataset_path={dataset_path}"
        )


def main():
    try:
        Fire(Main)
    except ValidationError as err:
        for e in err.errors():
            print(f"ERROR: {e['msg']} - have {e['input']}")


if __name__ == "__main__":
    main()
