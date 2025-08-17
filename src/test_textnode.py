import unittest

from textnode import TextNode, TextType, text_node_to_html_node


class TestTextNode(unittest.TestCase):
    def test_eq(self):
        node = TextNode("This is a text node", TextType.BOLD)
        node2 = f"TextNode(This is a text node, bold, None)"
        self.assertEqual(repr(node), node2)

    def test_noteq(self):
        node = TextNode("This is one text", TextType.TEXT)
        node2 = TextNode("This is another text", TextType.TEXT)
        self.assertNotEqual(node, node2)

    def test_url_none(self):
        node = TextNode("This is one text", TextType.TEXT)
        node2 = TextNode("This is one text", TextType.TEXT, None)
        self.assertEqual(node, node2)

    def test_url_differ(self):
        node = TextNode("This is one text", TextType.TEXT)
        node2 = TextNode("This is one text", TextType.TEXT, "boot.dev")
        self.assertNotEqual(node, node2)

    def test_same_url(self):
        node = TextNode("This is one text", TextType.TEXT, "boot.dev")
        node2 = f"TextNode(This is one text, text, boot.dev)"
        self.assertEqual(repr(node), node2)

    def test_dif_text_same_url(self):
        node = TextNode("This is one text", TextType.TEXT, "boot.dev")
        node2 = TextNode("This is another text", TextType.TEXT, "boot.dev")
        self.assertNotEqual(node, node2)

    def test_type_differ(self):
        node = TextNode("This is a text node", TextType.BOLD)
        node2 = TextNode("This is a text node", TextType.LINK)
        self.assertNotEqual(node, node2)

    def test_repr(self):
        node = TextNode("This is a text node", TextType.TEXT, "https://www.boot.dev")
        self.assertEqual(
            "TextNode(This is a text node, text, https://www.boot.dev)", repr(node)
        )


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

    def test_text(self):
        node = TextNode("This is a text node", TextType.TEXT)
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, None)
        self.assertEqual(html_node.value, "This is a text node")

    def test_image(self):
        node = TextNode("This is an image", TextType.IMAGE, "https://www.boot.dev")
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, "img")
        self.assertEqual(html_node.value, "")
        self.assertEqual(
            html_node.props,
            {"src": "https://www.boot.dev", "alt": "This is an image"},
        )

    def test_bold(self):
        node = TextNode("This is bold", TextType.BOLD)
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, "b")
        self.assertEqual(html_node.value, "This is bold")


if __name__ == "__main__":
    unittest.main()
