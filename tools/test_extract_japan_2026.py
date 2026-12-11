import unittest
from tools.extract_japan_2026 import Parser, ExtractError, extract

class LiteralParserTests(unittest.TestCase):
    def parse(self, source, refs=None):
        return Parser(source, refs).value()

    def test_nested_literals_and_trailing_commas(self):
        self.assertEqual(self.parse("{a:[1,true,null,],}"), {"a":[1,True,None]})

    def test_numeric_object_keys_become_strings(self):
        self.assertEqual(self.parse("{1:'one', 2:{3:'three'}}"), {"1":"one","2":{"3":"three"}})

    def test_unicode_and_escaped_quote(self):
        self.assertEqual(self.parse("['日本語', 'it\\'s fine']"), ["日本語","it's fine"])

    def test_javascript_escape_sequences(self):
        self.assertEqual(
            self.parse(r"['line\\nnext', 'tab\\tstop', '\\x41', '\\u65e5', '\\u{1F600}', 'slash\\\\path']"),
            ["line\nnext", "tab\tstop", "A", "日", "😀", "slash\\path"]
        )

    def test_javascript_line_continuation(self):
        self.assertEqual(self.parse("'two\\\\\nlines'"), "twolines")

    def test_rejects_legacy_octal_escape(self):
        with self.assertRaises(ExtractError):
            self.parse(r"'\\141'")

    def test_comments_are_ignored(self):
        self.assertEqual(self.parse("{/*x*/a:1,// y\n b:2}"), {"a":1,"b":2})

    def test_whitelisted_symbolic_reference(self):
        self.assertEqual(self.parse("{icon:ICONS.sun}", {"ICONS":{"sun":"sun-svg"}}), {"icon":"sun-svg"})

    def test_rejects_unknown_reference(self):
        with self.assertRaises(ExtractError):
            self.parse("{icon:ICONS.unknown}", {"ICONS":{"sun":"sun-svg"}})

    def test_rejects_executable_expression(self):
        for source in ("foo()", "1+2", "window.location", "undefined"):
            with self.subTest(source=source), self.assertRaises(ExtractError):
                self.parse(source)

    def test_rejects_duplicate_keys(self):
        with self.assertRaises(ExtractError):
            self.parse("{a:1,a:2}")

    def test_extracts_named_const_only_once(self):
        html = "const DATA = {a:1};"
        self.assertEqual(extract(html, "DATA"), {"a":1})
        with self.assertRaises(ExtractError):
            extract(html + " const DATA = {b:2};", "DATA")

if __name__ == "__main__":
    unittest.main()
