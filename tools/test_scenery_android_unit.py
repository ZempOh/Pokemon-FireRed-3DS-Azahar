from pathlib import Path
import tempfile
import unittest

from report_android_unit import summarize


class AndroidUnitReport(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.file = self.base / "TEST-private.xml"
        self.xml = """<testsuite tests="4" failures="1" errors="1" skipped="1">
          <testcase name="private"/>
          <testcase><failure>private assertion</failure></testcase>
          <testcase><error/></testcase>
          <testcase><skipped/></testcase>
        </testsuite>"""

    def test_summary_excludes_test_data(self):
        self.file.write_text(self.xml)
        self.assertEqual(summarize(self.base), dict(suites=1, passed=1, skipped=1, failed=2))

    def test_incomplete_or_contradictory_report(self):
        with self.assertRaises(ValueError):
            summarize(self.base)
        for xml in [self.xml.replace('tests="4"', 'tests="5"'),
                    self.xml.replace('failures="1"', 'failures="0"'),
                    self.xml.replace('<error/>', '<error/><skipped/>')]:
            with self.subTest(xml=xml), self.assertRaises(ValueError):
                self.file.write_text(xml)
                summarize(self.base)
