import unittest

from htmlnode import *


class TestHTMLNode(unittest.TestCase):
    def test_repr(self):
        node = HTMLNode()
        node2 = f"HTMLNode(None, None, [], {{}})"
        self.assertEqual(repr(node), node2)

    def test_props_to_html(self):
        node = HTMLNode(
            props={
                "href": "https://www.google.com",
                "target": "_blank",
            }
        )
        node2 = f' href="https://www.google.com" target="_blank"'
        self.assertEqual(node.props_to_html(), node2)

    def test_props_plus_repr(self):
        node = HTMLNode(
            tag="a", value=None, children=None, props={"href": "https://boot.dev"}
        )
        node2 = f"HTMLNode(a, None, [], {{'href': 'https://boot.dev'}})"
        result = node.props_to_html()
        result2 = f' href="https://boot.dev"'
        self.assertEqual(repr(node), node2)
        self.assertEqual(result, result2)


class TestLeafNode(unittest.TestCase):
    def test_leaf_to_html_p(self):
        node = LeafNode("p", "Hello, world!", {})
        self.assertEqual(node.to_html(), "<p>Hello, world!</p>")

    def test_leaf_to_html_a(self):
        node = LeafNode("a", "Do Not Click", {"href": "https://www.obvious.virus"})
        self.assertEqual(
            node.to_html(), '<a href="https://www.obvious.virus">Do Not Click</a>'
        )

    def test_leaf_to_html_code(self):
        node = LeafNode("code", "<stdio.h>")
        self.assertEqual(node.to_html(), "<code><stdio.h></code>")

    def test_leaf_to_html_raw_text(self):
        node = LeafNode(None, "Just text")
        self.assertEqual(node.to_html(), "Just text")

    def test_leaf_to_html_button(self):
        node = LeafNode("button", "Click me", {"type": "submit"})
        self.assertEqual(node.to_html(), '<button type="submit">Click me</button>')

    def test_leafnode_empty_value_raises(self):
        with self.assertRaises(ValueError) as context:
            LeafNode("p", "").to_html()
            self.assertEqual(
                str(context.exception),
                "LeafNode must have a non-empty value to render as html",
            )

    def test_leafnode_none_value_raises(self):
        with self.assertRaises(ValueError) as context:
            LeafNode("span", None).to_html()
            self.assertEqual(
                str(context.exception),
                "LeafNode must have a non-empty value to render as html",
            )

    def test_leafnode_no_value_raises(self):
        with self.assertRaises(TypeError):
            LeafNode("p").to_html()


class TestParentNode(unittest.TestCase):
    def test_to_html_with_children(self):
        child_node = LeafNode("span", "child")
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(parent_node.to_html(), "<div><span>child</span></div>")

    def test_to_html_with_grandchildren(self):
        grandchild_node = LeafNode("b", "grandchild")
        child_node = ParentNode("span", [grandchild_node])
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(
            parent_node.to_html(),
            "<div><span><b>grandchild</b></span></div>",
        )

    def test_to_html_with_children_props(self):
        grandchild_node = LeafNode(
            "a", "Do Not Click", {"href": "https://www.obvious.virus"}
        )
        grandchild_node2 = LeafNode("button", "Clicky", {"type": "submit"})
        child_node = ParentNode("span", [grandchild_node, grandchild_node2])
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(
            parent_node.to_html(),
            '<div><span><a href="https://www.obvious.virus">Do Not Click</a><button type="submit">Clicky</button></span></div>',
        )


if __name__ == "__main__":
    unittest.main()
