import json
import random
import sqlite3
import tempfile
import unittest
from pathlib import Path

from src.dataset import DATA_ROOT, load_questions, resolve_database

CHINOOK = DATA_ROOT / "chinook" / "chinook_spider.json"


class DatasetTests(unittest.TestCase):
    def test_chinook_questions_execute_and_cover_edge_cases(self):
        questions = load_questions(CHINOOK)
        self.assertEqual(len(questions), 10)
        order = [f"chinook-{i:02d}" for i in range(1, 11)]
        random.Random(42).shuffle(order)
        self.assertEqual([q["question_id"] for q in questions], order)
        self.assertTrue(all(set(q) == {"question_id", "question", "query", "db_id"} for q in questions))
        results = {}
        with sqlite3.connect(resolve_database("Chinook_Sqlite").as_uri() + "?mode=ro", uri=True) as conn:
            for question in questions:
                results[question["question_id"]] = conn.execute(question["query"]).fetchall()
        self.assertEqual([len(results[f"chinook-{i:02d}"]) for i in range(1, 11)], [8, 83, 5, 24, 4, 71, 6, 0, 494, 5])
        self.assertTrue(all(count == 0 for _, count in results["chinook-06"]))
        self.assertEqual(results["chinook-08"], [])

    def test_stable_ids_under_reordering_and_ignored_metadata(self):
        rows = [
            {"db_id": "example", "question": "List items.", "query": "SELECT name FROM item", "sql": {"ignored": True}},
            {"db_id": "example", "question": "Count items.", "query": "SELECT COUNT(*) FROM item"},
        ]
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "spider.json"
            path.write_text(json.dumps(rows))
            first = load_questions(path)
            path.write_text(json.dumps(rows[::-1]))
            second = load_questions(path)
            self.assertEqual(first, second[::-1])
            self.assertTrue(first[0]["question_id"].startswith("spider-"))
            self.assertNotIn("sql", first[0])
            path.write_text(json.dumps([rows[0], rows[0]]))
            with self.assertRaisesRegex(ValueError, "Duplicate question ID"):
                load_questions(path)

    def test_resolve_spider_and_missing_database(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            target = root / "spider" / "database" / "example" / "example.sqlite"
            target.parent.mkdir(parents=True)
            with sqlite3.connect(target):
                pass
            self.assertEqual(resolve_database("example", root), target)
            with self.assertRaises(FileNotFoundError):
                resolve_database("missing", root)
            with self.assertRaises(ValueError):
                resolve_database("../example", root)


if __name__ == "__main__":
    unittest.main()
