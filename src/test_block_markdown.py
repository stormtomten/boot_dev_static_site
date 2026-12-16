import unittest

from block_markdown import markdown_to_blocks


class TestMarkdownToBlocks(unittest.TestCase):
    def test_markdown_to_blocks(self):
        md = """
This is **bolded** paragraph

This is another paragraph with _italic_ text and `code` here
This is the same paragraph on a new line

- This is a list
- with items
"""
        blocks = markdown_to_blocks(md)
        self.assertEqual(
            blocks,
            [
                "This is **bolded** paragraph",
                "This is another paragraph with _italic_ text and `code` here\nThis is the same paragraph on a new line",
                "- This is a list\n- with items",
            ],
        )

    def test_markdown_to_blocks_single_block(self):
        self.assertEqual(markdown_to_blocks("Just one block"), ["Just one block"])

    def test_markdown_to_blocks_excess_blank_lines(self):
        md = "First block\n\n\n\nSecond block"
        self.assertEqual(markdown_to_blocks(md), ["First block", "Second block"])

    def test_markdown_to_blocks_trims_edges(self):
        md = "\n\n  First block  \n\n   Second block\n\n"
        self.assertEqual(markdown_to_blocks(md), ["First block", "Second block"])

    def test_markdown_to_blocks_empty(self):
        self.assertEqual(markdown_to_blocks(""), [])
        self.assertEqual(markdown_to_blocks("\n\n\n"), [])


if __name__ == "__main__":
    unittest.main()
