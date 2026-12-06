import os
import re
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))
from s3deploy_ignore import ignore_pattern, site_keys  # noqa: E402

SITE = ['index.html', 'favicon.ico', 'assets/style.css']

OTHERS = [
    '', 'i', 'index', 'index.htm', 'index.html.bak', 'index.htmlx', 'Index.html',
    'favicon.ic', 'favicon.ico/', 'favicon.png', 'assets', 'assets/', 'assets/style',
    'assets/style.css.map', 'assets/other.css', 'assets/style.css\n',
    'trans-game/index.html', 'trans-game/', 'homework/homework.html', 'homepage.html',
    'el-pato/pato_1.html', 'puro-es/index.html', 'kurthatesmath/index.html',
    'shit-people-wont-publish/unpublished.html', 'a/index.html', '/index.html',
    'x', '-', ']', '^', '\\', 'index.html\nindex.html',
]


class IgnorePatternTest(unittest.TestCase):
    def setUp(self):
        self.re = re.compile(ignore_pattern(SITE))

    def test_site_files_are_not_ignored(self):
        for key in SITE:
            self.assertIsNone(self.re.search(key), key)

    def test_everything_else_is_ignored(self):
        for key in OTHERS:
            self.assertIsNotNone(self.re.search(key), repr(key))

    def test_special_characters(self):
        keys = ['a-b/[x]^.css', 'c\\d', 'e]f', 'g^h']
        pat = re.compile(ignore_pattern(keys))
        for key in keys:
            self.assertIsNone(pat.search(key), key)
        for key in ['a-b/[x]^.cs', 'a-b/x^.css', 'cd', 'c\\\\d', 'ef', 'gh', 'a', 'ab']:
            self.assertIsNotNone(pat.search(key), key)

    def test_prefix_keys(self):
        pat = re.compile(ignore_pattern(['a', 'ab', 'abc/d']))
        for key in ['a', 'ab', 'abc/d']:
            self.assertIsNone(pat.search(key), key)
        for key in ['', 'b', 'abc', 'abc/', 'abd', 'aa', 'abc/de', 'abc/dd']:
            self.assertIsNotNone(pat.search(key), key)

    def test_empty_file_list_is_an_error(self):
        with self.assertRaises(ValueError):
            ignore_pattern([])

    def test_site_keys(self):
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, 'assets'))
            for key in SITE:
                open(os.path.join(d, key), 'w').close()
            self.assertEqual(site_keys(d), sorted(SITE))


if __name__ == '__main__':
    unittest.main()
