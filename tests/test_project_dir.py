# -*- coding: utf-8 -*-
"""Test della cartella del progetto (tools\\project_dir.py)."""
import os
import sys
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, 'tools'))

import project_dir as pd  # noqa: E402


class TestProjectDir(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        old = os.environ.get(pd.PROJECT_ENV)
        self.addCleanup(lambda: os.environ.__setitem__(pd.PROJECT_ENV, old) if old is not None
                        else os.environ.pop(pd.PROJECT_ENV, None))

    def test_project(self):
        os.environ[pd.PROJECT_ENV] = self.tmp.name
        self.assertEqual(pd.project_dir(), self.tmp.name)
        self.assertEqual(pd.output_dir(('py-Software', 'py-Zen'), ('custom',)),
                         os.path.join(self.tmp.name, 'py-Software', 'py-Zen'))

    def test_without_project(self):
        os.environ[pd.PROJECT_ENV] = os.path.join(self.tmp.name, 'manca')
        self.assertIsNone(pd.project_dir())
        self.assertEqual(pd.output_dir(('py-Software', 'py-Zen'), ('custom',)),
                         os.path.join(REPO, 'dist', 'custom'))


if __name__ == '__main__':
    unittest.main()
