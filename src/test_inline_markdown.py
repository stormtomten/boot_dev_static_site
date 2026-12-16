import unittest

from inline_markdown import (
    extract_markdown_images,
    extract_markdown_links,
    split_nodes_delimiter,
    split_nodes_image,
    split_nodes_link,
    text_to_textnodes,
)
from textnode import TextNode, TextType


class TestSplitNodes(unittest.TestCase):
    def test_split_code_delimiter(self):
        input_nodes = [TextNode("This is `code` text", TextType.TEXT)]
        expected = [
            TextNode("This is ", TextType.TEXT),
            TextNode("code", TextType.CODE),
            TextNode(" text", TextType.TEXT),
        ]
        result = split_nodes_delimiter(input_nodes, "`", TextType.CODE)

        assert len(result) == len(expected)
        for res_node, exp_node in zip(result, expected):
            assert res_node.text == exp_node.text
            assert res_node.text_type == exp_node.text_type

    def test_split_bold_delimiter(self):
        input_nodes = [TextNode("This is **bold** text", TextType.TEXT)]
        expected = [
            TextNode("This is ", TextType.TEXT),
            TextNode("bold", TextType.BOLD),
            TextNode(" text", TextType.TEXT),
        ]
        result = split_nodes_delimiter(input_nodes, "**", TextType.BOLD)

        assert len(result) == len(expected)
        for res_node, exp_node in zip(result, expected):
            assert res_node.text == exp_node.text
            assert res_node.text_type == exp_node.text_type

    def test_split_italic_with_two_and_at_end_delimiter(self):
        input_nodes = [
            TextNode("This is _italic_ text with some more _italic_", TextType.TEXT)
        ]
        expected = [
            TextNode("This is ", TextType.TEXT),
            TextNode("italic", TextType.ITALIC),
            TextNode(" text with some more ", TextType.TEXT),
            TextNode("italic", TextType.ITALIC),
            # TextNode("", TextType.TEXT),
        ]
        result = split_nodes_delimiter(input_nodes, "_", TextType.ITALIC)

        assert len(result) == len(expected)
        for res_node, exp_node in zip(result, expected):
            assert res_node.text == exp_node.text
            assert res_node.text_type == exp_node.text_type

    def test_bold_plus_code_delimiter(self):
        input_nodes = [TextNode("word with **bold** and `code`", TextType.TEXT)]
        # First, process code
        step1 = split_nodes_delimiter(input_nodes, "`", TextType.CODE)
        # Then, process bold on the resulting nodes
        final_result = split_nodes_delimiter(step1, "**", TextType.BOLD)
        # Now, check the output structure

        expected = [
            TextNode("word with ", TextType.TEXT),
            TextNode("bold", TextType.BOLD),
            TextNode(" and ", TextType.TEXT),
            TextNode("code", TextType.CODE),
            # TextNode("", TextType.TEXT),
        ]

        assert len(final_result) == len(expected)
        for res_node, exp_node in zip(final_result, expected):
            assert res_node.text == exp_node.text
            assert res_node.text_type == exp_node.text_type

    def test_split_code_delimiter_invalid_markdown(self):
        input_nodes = [
            TextNode("This is `code text`", TextType.TEXT),
            TextNode("this is `bad markdown", TextType.TEXT),
        ]

        with self.assertRaises(Exception) as context:
            split_nodes_delimiter(input_nodes, "`", TextType.CODE)
        self.assertEqual(
            str(context.exception),
            "Invalid MarkDown syntax",
            r"(?<!!)\[([^\[\]]*)\]\(([^\(\)]*)\)",
        )

    def test_extract_markdown_images(self):
        matches = extract_markdown_images(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png)"
        )
        self.assertListEqual([("image", "https://i.imgur.com/zjjcJKZ.png")], matches)

    def test_extract_markdown_two_images(self):
        matches = extract_markdown_images(
            "This is text with a ![rick roll](https://i.imgur.com/aKaOqIh.gif) and ![obi wan](https://i.imgur.com/fJRm4Vk.jpeg)"
        )
        self.assertListEqual(
            [
                ("rick roll", "https://i.imgur.com/aKaOqIh.gif"),
                ("obi wan", "https://i.imgur.com/fJRm4Vk.jpeg"),
            ],
            matches,
        )
        non_matches = extract_markdown_images(
            "This is text with a link [to boot dev](https://www.boot.dev) and [to youtube](https://www.youtube.com/@bootdotdev)"
        )
        self.assertNotEqual(
            [
                ("to boot dev", "https://www.boot.dev"),
                ("to youtube", "https://www.youtube.com/@bootdotdev"),
            ],
            non_matches,
        )

    def test_extract_markdown_links(self):
        matches = extract_markdown_links(
            "This is text with a link [to boot dev](https://www.boot.dev) and [to youtube](https://www.youtube.com/@bootdotdev)"
        )
        self.assertEqual(
            [
                ("to boot dev", "https://www.boot.dev"),
                ("to youtube", "https://www.youtube.com/@bootdotdev"),
            ],
            matches,
        )
        non_matches = extract_markdown_links(
            "This is text with a ![rick roll](https://i.imgur.com/aKaOqIh.gif) and ![obi wan](https://i.imgur.com/fJRm4Vk.jpeg)"
        )
        self.assertNotEqual(
            [
                ("rick roll", "https://i.imgur.com/aKaOqIh.gif"),
                ("obi wan", "https://i.imgur.com/fJRm4Vk.jpeg"),
            ],
            non_matches,
        )

    def test_split_images(self):
        node = TextNode(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png) and another ![second image](https://i.imgur.com/3elNhQu.png)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_image([node])
        self.assertListEqual(
            [
                TextNode("This is text with an ", TextType.TEXT),
                TextNode("image", TextType.IMAGE, "https://i.imgur.com/zjjcJKZ.png"),
                TextNode(" and another ", TextType.TEXT),
                TextNode(
                    "second image", TextType.IMAGE, "https://i.imgur.com/3elNhQu.png"
                ),
            ],
            new_nodes,
        )

    def test_split_images_single_only(self):
        node = TextNode("![image](https://i.imgur.com/zjjcJKZ.png)", TextType.TEXT)
        new_nodes = split_nodes_image([node])
        self.assertListEqual(
            [TextNode("image", TextType.IMAGE, "https://i.imgur.com/zjjcJKZ.png")],
            new_nodes,
        )

    def test_split_images_adjacent_images(self):
        node = TextNode(
            "![image](https://i.imgur.com/zjjcJKZ.png)![second image](https://i.imgur.com/3elNhQu.png)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_image([node])
        self.assertListEqual(
            [
                TextNode("image", TextType.IMAGE, "https://i.imgur.com/zjjcJKZ.png"),
                TextNode(
                    "second image", TextType.IMAGE, "https://i.imgur.com/3elNhQu.png"
                ),
            ],
            new_nodes,
        )

    def test_split_images_adjacent_images_whitespace(self):
        node = TextNode(
            "![image](https://i.imgur.com/zjjcJKZ.png) ![second image](https://i.imgur.com/3elNhQu.png)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_image([node])
        self.assertListEqual(
            [
                TextNode("image", TextType.IMAGE, "https://i.imgur.com/zjjcJKZ.png"),
                TextNode(" ", TextType.TEXT),
                TextNode(
                    "second image", TextType.IMAGE, "https://i.imgur.com/3elNhQu.png"
                ),
            ],
            new_nodes,
        )

    def test_split_images_start_end(self):
        node = TextNode(
            "![image](https://i.imgur.com/zjjcJKZ.png) some text ![second image](https://i.imgur.com/3elNhQu.png)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_image([node])
        self.assertListEqual(
            [
                TextNode("image", TextType.IMAGE, "https://i.imgur.com/zjjcJKZ.png"),
                TextNode(" some text ", TextType.TEXT),
                TextNode(
                    "second image", TextType.IMAGE, "https://i.imgur.com/3elNhQu.png"
                ),
            ],
            new_nodes,
        )

    def test_split_images_no_image(self):
        node = TextNode("There's no image here!", TextType.TEXT)
        new_nodes = split_nodes_image([node])
        self.assertListEqual(
            [TextNode("There's no image here!", TextType.TEXT)], new_nodes
        )

    def test_split_images_ignores_links(self):
        node = TextNode(
            "This is a [link](https://example.com) not an image but ![this is](https://i.imgur.com/3elNhQu.png)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_image([node])
        self.assertListEqual(
            [
                TextNode(
                    "This is a [link](https://example.com) not an image but ",
                    TextType.TEXT,
                ),
                TextNode("this is", TextType.IMAGE, "https://i.imgur.com/3elNhQu.png"),
            ],
            new_nodes,
        )

    def test_split_images_preserve_non_text_node(self):
        node = TextNode(
            "This is ![an image](https://i.imgur.com/3elNhQu.png) the end",
            TextType.TEXT,
        )
        new_nodes = split_nodes_image([TextNode("bold", TextType.BOLD), node])
        self.assertListEqual(
            [
                TextNode("bold", TextType.BOLD),
                TextNode(
                    "This is ",
                    TextType.TEXT,
                ),
                TextNode("an image", TextType.IMAGE, "https://i.imgur.com/3elNhQu.png"),
                TextNode(
                    " the end",
                    TextType.TEXT,
                ),
            ],
            new_nodes,
        )

    def test_split_links(self):
        node = TextNode(
            "This is text with a [first](https://example.com/first) and another [second link](https://example.com/second)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_link([node])
        self.assertListEqual(
            [
                TextNode("This is text with a ", TextType.TEXT),
                TextNode("first", TextType.LINK, "https://example.com/first"),
                TextNode(" and another ", TextType.TEXT),
                TextNode("second link", TextType.LINK, "https://example.com/second"),
            ],
            new_nodes,
        )

    def test_split_links_single_only(self):
        node = TextNode("[link](https://example.com/link)", TextType.TEXT)
        new_nodes = split_nodes_link([node])
        self.assertListEqual(
            [TextNode("link", TextType.LINK, "https://example.com/link")],
            new_nodes,
        )

    def test_split_links_adjacent_links(self):
        node = TextNode(
            "[first](https://example.com/first)[second link](https://example.com/second)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_link([node])
        self.assertListEqual(
            [
                TextNode("first", TextType.LINK, "https://example.com/first"),
                TextNode("second link", TextType.LINK, "https://example.com/second"),
            ],
            new_nodes,
        )

    def test_split_links_adjacent_links_whitespace(self):
        node = TextNode(
            "[first](https://example.com/first) [second link](https://example.com/second)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_link([node])
        self.assertListEqual(
            [
                TextNode("first", TextType.LINK, "https://example.com/first"),
                TextNode(" ", TextType.TEXT),
                TextNode("second link", TextType.LINK, "https://example.com/second"),
            ],
            new_nodes,
        )

    def test_split_links_start_end(self):
        node = TextNode(
            "[first](https://example.com/first) some text [second link](https://example.com/second)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_link([node])
        self.assertListEqual(
            [
                TextNode("first", TextType.LINK, "https://example.com/first"),
                TextNode(" some text ", TextType.TEXT),
                TextNode("second link", TextType.LINK, "https://example.com/second"),
            ],
            new_nodes,
        )

    def test_split_links_no_link(self):
        node = TextNode("There's no link here!", TextType.TEXT)
        new_nodes = split_nodes_link([node])
        self.assertListEqual(
            [TextNode("There's no link here!", TextType.TEXT)], new_nodes
        )

    def test_split_links_ignores_images(self):
        node = TextNode(
            "This is an ![image](https://i.imgur.com/3elNhQu.png) not a link but [this is](https://example.com)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_link([node])
        self.assertListEqual(
            [
                TextNode(
                    "This is an ![image](https://i.imgur.com/3elNhQu.png) not a link but ",
                    TextType.TEXT,
                ),
                TextNode("this is", TextType.LINK, "https://example.com"),
            ],
            new_nodes,
        )

    def test_split_links_preserve_non_text_node(self):
        node = TextNode(
            "This is [a link](https://example.com) the end",
            TextType.TEXT,
        )
        new_nodes = split_nodes_link([TextNode("bold", TextType.BOLD), node])
        self.assertListEqual(
            [
                TextNode("bold", TextType.BOLD),
                TextNode("This is ", TextType.TEXT),
                TextNode("a link", TextType.LINK, "https://example.com"),
                TextNode(" the end", TextType.TEXT),
            ],
            new_nodes,
        )

    def test_text_to_textnodes(self):
        text = "This is **text** with an _italic_ word and a `code block` and an ![obi wan image](https://i.imgur.com/fJRm4Vk.jpeg) and a [link](https://boot.dev)"

        new_nodes = text_to_textnodes(text)

        self.assertListEqual(
            [
                TextNode("This is ", TextType.TEXT),
                TextNode("text", TextType.BOLD),
                TextNode(" with an ", TextType.TEXT),
                TextNode("italic", TextType.ITALIC),
                TextNode(" word and a ", TextType.TEXT),
                TextNode("code block", TextType.CODE),
                TextNode(" and an ", TextType.TEXT),
                TextNode(
                    "obi wan image", TextType.IMAGE, "https://i.imgur.com/fJRm4Vk.jpeg"
                ),
                TextNode(" and a ", TextType.TEXT),
                TextNode("link", TextType.LINK, "https://boot.dev"),
            ],
            new_nodes,
        )

    def test_text_to_textnodes_plain_text(self):
        text = "This is just plain text"
        new_nodes = text_to_textnodes(text)
        self.assertListEqual(
            [TextNode("This is just plain text", TextType.TEXT)], new_nodes
        )

    def test_text_to_textnodes_code_shields_delimiters(self):
        text = "Use `snake_case_name` and _real italic_"
        new_nodes = text_to_textnodes(text)
        self.assertListEqual(
            [
                TextNode("Use ", TextType.TEXT),
                TextNode("snake_case_name", TextType.CODE),
                TextNode(" and ", TextType.TEXT),
                TextNode("real italic", TextType.ITALIC),
            ],
            new_nodes,
        )


if __name__ == "__main__":
    unittest.main()
