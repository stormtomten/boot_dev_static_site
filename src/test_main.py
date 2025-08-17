import unittest

import textnode
from htmlnode import LeafNode
from main import *
from textnode import TextNode, TextType


class TestTextToLeaf(unittest.TestCase):
    def test_text(self):
        node = TextNode("This is a text node", TextType.TEXT)
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, None)
        self.assertEqual(html_node.value, "This is a text node")

    def test_italic(self):
        node = TextNode("This should be in italics", TextType.ITALIC)
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, "i")
        self.assertEqual(html_node.to_html(), f"<i>{node.text}</i>")

    def test_link(self):
        node = TextNode("Do Not Click", TextType.LINK, "https://www.obvious.virus")
        html_node = text_node_to_html_node(node)
        self.assertEqual(
            html_node.to_html(), '<a href="https://www.obvious.virus">Do Not Click</a>'
        )

    def test_img(self):
        node = TextNode("A Pigglet", TextType.IMAGE, "https://pigglet.png")
        html_node = text_node_to_html_node(node)
        self.assertIn("src", html_node.props)
        self.assertIn("alt", html_node.props)
        self.assertEqual(html_node.props["src"], "https://pigglet.png")
        self.assertEqual(html_node.props["alt"], "A Pigglet")


if __name__ == "__main__":
    unittest.main()
