import unittest
from autoresearch.literature_review import body_location


class PrimaryPages(unittest.TestCase):
    def test_body_pages(self):
        for s in ['第6–7页 Proposition 1.3', '第 6 至 7 页', '第6—7页', '第 6-7 页', '第6页', 'pp. 6-7']:
            self.assertTrue(body_location(s), s)

    def test_missing_invalid_or_abstract(self):
        for s in ['第7–6页', '第0–7页', '第六章', '第6–7节', '第6–页', '第6–7页摘要', 'abstract 第6–7页']:
            self.assertFalse(body_location(s), s)
