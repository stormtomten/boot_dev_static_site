import unittest

from block_markdown import (
    BlockType,
    block_to_block_type,
    markdown_to_blocks,
    markdown_to_html_node,
)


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


class TestBlockToBlockType(unittest.TestCase):
    def test_block_to_block_type_headings(self):
        for level in range(1, 7):
            with self.subTest(level=level):
                block = f"{'#' * level} Heading {level}"
                self.assertEqual(block_to_block_type(block), BlockType.HEADING)

    def test_block_to_block_type_seven_hashes_is_paragraph(self):
        self.assertEqual(
            block_to_block_type("####### Too many hashes"),
            BlockType.PARAGRAPH,
        )

    def test_block_to_block_type_heading_requires_space(self):
        self.assertEqual(block_to_block_type("#no space"), BlockType.PARAGRAPH)

    def test_block_to_block_type_code(self):
        block = "```\ncode()\n```"
        self.assertEqual(block_to_block_type(block), BlockType.CODE)

    def test_block_to_block_type_unclosed_code_is_paragraph(self):
        self.assertEqual(
            block_to_block_type("```\ncode without closing fence"),
            BlockType.PARAGRAPH,
        )

    def test_block_to_block_type_missing_opening_fence_is_paragraph(self):
        self.assertEqual(
            block_to_block_type("code without opening fence\n```"),
            BlockType.PARAGRAPH,
        )

    def test_block_to_block_type_quote(self):
        self.assertEqual(block_to_block_type("> quote"), BlockType.QUOTE)

    def test_block_to_block_type_multiline_quote(self):
        block = "> line one\n> line two"
        self.assertEqual(block_to_block_type(block), BlockType.QUOTE)

    def test_block_to_block_type_quote_without_space(self):
        block = ">line one\n>line two"
        self.assertEqual(block_to_block_type(block), BlockType.QUOTE)

    def test_block_to_block_type_quote_requires_every_line(self):
        block = "> line one\nnot quoted"
        self.assertEqual(block_to_block_type(block), BlockType.PARAGRAPH)

    def test_block_to_block_type_unordered_list(self):
        block = "- one\n- two\n- three"
        self.assertEqual(block_to_block_type(block), BlockType.UNORDERED_LIST)

    def test_block_to_block_type_unordered_list_single_item(self):
        self.assertEqual(block_to_block_type("- one"), BlockType.UNORDERED_LIST)

    def test_block_to_block_type_unordered_list_requires_marker_every_line(self):
        block = "- one\nnot an item"
        self.assertEqual(block_to_block_type(block), BlockType.PARAGRAPH)

    def test_block_to_block_type_unordered_list_requires_space(self):
        self.assertEqual(block_to_block_type("-one"), BlockType.PARAGRAPH)

    def test_block_to_block_type_ordered_list(self):
        block = "1. first\n2. second\n3. third"
        self.assertEqual(block_to_block_type(block), BlockType.ORDERED_LIST)

    def test_block_to_block_type_ordered_list_multi_digit(self):
        block = "\n".join(f"{i}. item" for i in range(1, 11))
        self.assertEqual(block_to_block_type(block), BlockType.ORDERED_LIST)

    def test_block_to_block_type_ordered_list_requires_sequence(self):
        block = "1. first\n3. third"
        self.assertEqual(block_to_block_type(block), BlockType.PARAGRAPH)

    def test_block_to_block_type_ordered_list_must_start_at_one(self):
        self.assertEqual(
            block_to_block_type("2. second\n3. third"),
            BlockType.PARAGRAPH,
        )

    def test_block_to_block_type_ordered_list_requires_marker_every_line(self):
        block = "1. first\nsecond item"
        self.assertEqual(block_to_block_type(block), BlockType.PARAGRAPH)

    def test_block_to_block_type_paragraph(self):
        self.assertEqual(
            block_to_block_type("This is a paragraph"),
            BlockType.PARAGRAPH,
        )

    def test_block_to_block_type_multiline_paragraph(self):
        block = "This is a paragraph\nthat spans two lines"
        self.assertEqual(block_to_block_type(block), BlockType.PARAGRAPH)


class TestBlockToHTML(unittest.TestCase):
    def test_paragraphs(self):
        md = """
This is **bolded** paragraph
text in a p
tag here

This is another paragraph with _italic_ text and `code` here

"""

        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><p>This is <b>bolded</b> paragraph text in a p tag here</p><p>This is another paragraph with <i>italic</i> text and <code>code</code> here</p></div>",
        )

    def test_codeblock(self):
        md = """
```
This is text that _should_ remain
the **same** even with inline stuff
```
"""

        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><pre><code>This is text that _should_ remain\nthe **same** even with inline stuff\n</code></pre></div>",
        )

    def test_headings(self):
        md = """
# Heading 1

## Heading 2 with **bold**

###### Heading 6
"""
        self.assertEqual(
            markdown_to_html_node(md).to_html(),
            "<div><h1>Heading 1</h1><h2>Heading 2 with <b>bold</b></h2><h6>Heading 6</h6></div>",
        )

    def test_blockquote(self):
        md = """
> This is a quote
> with **bold** text
"""
        self.assertEqual(
            markdown_to_html_node(md).to_html(),
            "<div><blockquote>This is a quote with <b>bold</b> text</blockquote></div>",
        )

    def test_unordered_list(self):
        md = """
- item one
- item two with _italic_
"""
        self.assertEqual(
            markdown_to_html_node(md).to_html(),
            "<div><ul><li>item one</li><li>item two with <i>italic</i></li></ul></div>",
        )

    def test_ordered_list(self):
        md = """
1. first
2. second with `code`
"""
        self.assertEqual(
            markdown_to_html_node(md).to_html(),
            "<div><ol><li>first</li><li>second with <code>code</code></li></ol></div>",
        )

    def test_mixed_blocks(self):
        md = """
# Title

A paragraph.

- one
- two
"""
        self.assertEqual(
            markdown_to_html_node(md).to_html(),
            "<div><h1>Title</h1><p>A paragraph.</p><ul><li>one</li><li>two</li></ul></div>",
        )


if __name__ == "__main__":
    unittest.main()
