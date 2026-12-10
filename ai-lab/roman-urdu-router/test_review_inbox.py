import tempfile
import unittest
from pathlib import Path
from review_inbox import read_rows, render


class ReviewTests(unittest.TestCase):
    def test_escapes_input_and_includes_queue(self):
        page = render({'x"': {'text': '<script>alert(1)</script>'}}, {'x"': {'action': 'route', 'queue': 'refund', 'reasons': ['<b>']}})
        self.assertIn('data-id="x&quot;"', page)
        self.assertNotIn('<script>alert(1)</script>', page)
        self.assertIn('&lt;script&gt;', page)
        self.assertIn('&lt;b&gt;', page)
        self.assertIn('value="refund" selected', page)

    def test_review_has_no_selected_queue(self):
        page = render({'a': {'text': 'help'}}, {'a': {'action': 'review', 'queue': None, 'reasons': ['weak_preference']}})
        self.assertIn('1 flagged for review', page)
        self.assertNotIn(' selected', page)

    def test_rejects_mismatched_ids(self):
        with self.assertRaisesRegex(ValueError, 'identical IDs'):
            render({'a': {}}, {'b': {}})

    def test_rejects_invalid_queue(self):
        with self.assertRaisesRegex(ValueError, 'invalid action or queue'):
            render({'a': {'text': 'help'}}, {'a': {'action': 'route', 'queue': 'other'}})

    def test_duplicate_id_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory) / 'data.jsonl'
            p.write_text('{"id":"a"}\n{"id":"a"}\n', encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'duplicate'):
                read_rows(p)


if __name__ == '__main__':
    unittest.main()
