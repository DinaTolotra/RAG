from pathlib import Path

from langchain_text_splitters import RecursiveCharacterTextSplitter as PySplitter
from langchain_text_splitters import MarkdownTextSplitter as MdSplitter
from langchain_text_splitters import Language

from src.model import ExtendedSource


class Indexer:
    def __init__(self, max_chunk_size: int):
        self._max_chunk_size = max_chunk_size
        self._init_corpus_path()
        self._init_file_list()
        self._init_chunker()

    def _get_file_content(self, file: Path) -> str | None:
        try:
            content: str
            with open(file, "r", encoding="utf-8") as f:
                content = f.read()
            return content
        except FileNotFoundError:
            print("File does not exist:", str(file.absolute()))
        except PermissionError:
            print("Insufficient permissions to open the file:",
                  str(file.absolute()))
        except UnicodeDecodeError:
            print("File is not valid UTF-8 text:", str(file.absolute()))
        except OSError as err:
            print(f"OS error occurred: {err}")
        return None

    def _wrap_chunk_list(
            self,
            file: Path,
            chunk_list: list[str]
            ) -> list[ExtendedSource]:
        source_list: list[ExtendedSource] = []
        last_index = 0
        for chunk in chunk_list:
            first_index = last_index
            last_index += len(chunk)
            source = ExtendedSource(
                file_path=str(file.absolute()),
                first_character_index=first_index,
                last_character_index=last_index - 1,
                content=chunk
            )
            source_list.append(source)
        return source_list

    def chunk_md_file(self) -> list[ExtendedSource]:
        source_list: list[ExtendedSource] = []
        for file in self._markdown_file_list:
            content = self._get_file_content(file)
            if content is None:
                continue
            chunk_list = self._md_splitter.split_text(content)
            file_source_list = self._wrap_chunk_list(file, chunk_list)
            source_list.extend(file_source_list)
        return source_list

    def chunk_py_file(self) -> list[ExtendedSource]:
        source_list: list[ExtendedSource] = []
        for file in self._python_file_list:
            content = self._get_file_content(file)
            if content is None:
                continue
            chunk_list = self._py_splitter.split_text(content)
            file_source_list = self._wrap_chunk_list(file, chunk_list)
            source_list.extend(file_source_list)
        return source_list

    def _init_chunker(self) -> None:
        self._py_splitter = PySplitter.from_language(
            Language.PYTHON,
            chunk_size=self._max_chunk_size
        )
        self._md_splitter = MdSplitter(
            chunk_size=self._max_chunk_size
        )

    def _init_corpus_path(self) -> None:
        corpus_path_str = "data/raw"
        self._corpus_path = Path(corpus_path_str)
        if not self._corpus_path.exists():
            raise RuntimeError(f"{corpus_path_str} does not exist")

    def _init_file_list(self) -> None:
        self._python_file_list = self._get_list_file("*.py")
        self._markdown_file_list = self._get_list_file("*.md")

    def _get_list_file(self, p: str) -> list[Path]:
        return [f for f in self._corpus_path.rglob(p) if f.is_file()]
