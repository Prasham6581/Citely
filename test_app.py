import unittest

from app import api
from httpcheck import request
from search import Index, passages


class SearchTests(unittest.TestCase):
    def setUp(self):
        self.pages = api("/api/sample", {})["pages"]
        self.index = Index(self.pages)

    def test_page_number(self):
        self.assertEqual(self.index.rank("What is a hash collision?")[0]["page"], 3)

    def test_unknown_question(self):
        self.assertEqual(self.index.rank("where is the exam room?"), [])

    def test_blank_page_keeps_numbering(self):
        self.assertEqual(Index(["", "hello"]).rank("HELLO")[0]["page"], 2)

    def test_stop_words(self):
        self.assertEqual(self.index.rank("the and of"), [])

    def test_coverage(self):
        self.assertFalse(self.index.rank("hash cat dog"))
        self.assertTrue(self.index.rank("hash cat dog", threshold=0.3))

    def test_overlap(self):
        windows = list(passages(["one two three four five"], 3, 1))
        self.assertEqual([w[1] for w in windows], ["one two three", "three four five"])

    def test_distinct_pages(self):
        hits = Index(["hash " * 100, "hash table"], 5, 2).rank("hash")
        self.assertEqual(sorted(h["page"] for h in hits), [1, 2])

    def test_web(self):
        self.assertIn(b"Citely", request(api)[1])
        pages = request(api, "/api/sample", {})[1]["pages"]
        response = request(api, "/api/search", {"pages": pages, "query": "memoization"})
        self.assertEqual(response[1]["hits"][0]["page"], 7)

    def test_bad_file(self):
        self.assertEqual(request(api, "/api/pdf", {"file": "SGVsbG8="})[0], 400)

    def test_empty_notes(self):
        with self.assertRaises(ValueError):
            api("/api/search", {"query": "terms", "pages": [" "]})
