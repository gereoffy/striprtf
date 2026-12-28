import unittest

from striprtf.striprtf import rtf_to_text


class TestUcWithoutNumber(unittest.TestCase):
    def test_no_exception(self):
        self.assertEqual("", rtf_to_text(r"{\rtf1\uc}"))
        self.assertEqual("text", rtf_to_text(r"{\rtf1\uc text}"))

    def test_default_value_is_kept(self):
        self.assertEqual("Ab", rtf_to_text(r"{\rtf1\uc \u65 ?b}"))

    def test_previous_value_is_kept(self):
        self.assertEqual("Ab", rtf_to_text(r"{\rtf1\uc2\uc \u65 ??b}"))
        self.assertEqual("A?b", rtf_to_text(r"{\rtf1\uc0\uc \u65 ?b}"))


if __name__ == "__main__":
    unittest.main()
