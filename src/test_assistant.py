import unittest

from assistant import Retriever, tokens
from evaluate import grade


class RetrievalTests(unittest.TestCase):
    def test_tokens(self):
        self.assertEqual(tokens("What is Machine Learning?"), ["machine", "learning"])

    def test_page_search(self):
        passages = Retriever().search("minimum aggregate percentage general academic-stream admission", 3)
        self.assertTrue(passages)
        self.assertTrue(all(p["page"] >= 1 and p["text"] for p in passages))
        self.assertIn(3, [p["page"] for p in passages])

    def test_grade_requires_reference_page(self):
        q = {"type": "easy", "required_terms": ["8"], "pages": [3]}
        self.assertEqual(grade(q, "8 semesters [p.3]", [{"page": 3}])[0], 1)
        self.assertEqual(grade(q, "8 semesters [p.9]", [{"page": 9}])[0], 0)

    def test_abstention(self):
        q = {"type": "absent", "pages": []}
        self.assertEqual(grade(q, "Not found in the document.", [])[0], 1)


if __name__ == "__main__":
    unittest.main()
