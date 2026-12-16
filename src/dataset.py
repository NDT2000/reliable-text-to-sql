"""Question ingestion and SQLite database resolution for Chinook and Spider."""
import hashlib
import json
import re
from pathlib import Path

DATA_ROOT = Path(__file__).resolve().parents[1] / "data"
_DB_ID = re.compile(r"[A-Za-z0-9_-]+")
_REQUIRED_FIELDS = ("question", "query", "db_id")


def load_questions(path: str | Path) -> list[dict[str, str]]:
    """Normalize required fields, preserve committed order, and assign stable IDs.

    A custom dataset can supply an explicit question_id. Spider rows without
    one receive a SHA-256 ID of the exact (db_id, question, query) triple.
    Duplicate IDs are an error; distinct copies of identical examples must have
    explicit IDs assigned before committing the question file.
    """
    rows = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(rows, list):
        raise ValueError("Question file must contain a JSON array")
    questions = []
    seen = set()
    for index, row in enumerate(rows):
        if not isinstance(row, dict) or any(
            not isinstance(row.get(key), str) or not row[key].strip()
            for key in _REQUIRED_FIELDS
        ):
            raise ValueError(f"Invalid question at index {index}: required nonempty string fields {_REQUIRED_FIELDS}")
        if not _DB_ID.fullmatch(row["db_id"]):
            raise ValueError(f"Invalid db_id at index {index}")
        if "question_id" in row:
            question_id = row["question_id"]
            if not isinstance(question_id, str) or not question_id.strip():
                raise ValueError(f"Invalid question_id at index {index}")
        else:
            encoded = json.dumps(
                [row["db_id"], row["question"], row["query"]],
                ensure_ascii=False, separators=(",", ":")
            ).encode("utf-8")
            question_id = "spider-" + hashlib.sha256(encoded).hexdigest()
        if question_id in seen:
            raise ValueError(f"Duplicate question ID: {question_id}")
        seen.add(question_id)
        questions.append({"question_id": question_id, **{key: row[key] for key in _REQUIRED_FIELDS}})
    return questions


def resolve_database(db_id: str, data_root: str | Path = DATA_ROOT) -> Path:
    """Resolve a known db_id without relying on the current working directory."""
    if not isinstance(db_id, str) or not _DB_ID.fullmatch(db_id):
        raise ValueError(f"Invalid db_id: {db_id!r}")
    root = Path(data_root).resolve()
    if db_id == "Chinook_Sqlite":
        path = root / "chinook" / "Chinook_Sqlite.sqlite"
    else:
        path = root / "spider" / "database" / db_id / f"{db_id}.sqlite"
    if not path.is_file():
        raise FileNotFoundError(f"Database {db_id!r} not found at {path}")
    return path
