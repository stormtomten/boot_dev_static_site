import re
from collections.abc import Callable

from textnode import TextNode, TextType

DELIMITER_RULES: tuple[tuple[str, TextType], ...] = (
    ("`", TextType.CODE),
    ("**", TextType.BOLD),
    ("_", TextType.ITALIC),
)


def split_nodes_delimiter(old_nodes, delimiter, text_type) -> list[TextNode]:
    new_nodes = []
    for node in old_nodes:
        if node.text_type != TextType.TEXT:
            new_nodes.append(node)
            continue
        parts = node.text.split(delimiter)

        if len(parts) % 2 == 0:
            raise Exception("Invalid MarkDown syntax")

        new_parts = []
        for i in range(len(parts)):
            if not parts[i]:
                continue
            if i % 2 == 0:
                new_parts.append(TextNode(parts[i], TextType.TEXT))
            else:
                new_parts.append(TextNode(parts[i], text_type))

        new_nodes.extend(new_parts)
    return new_nodes


def extract_markdown_images(text):
    # matches = re.findall(r"!\[(.*?)\]\((.*?)\)", text) # My test
    matches = re.findall(r"!\[([^\[\]]*)\]\(([^\(\)]*)\)", text)
    return matches


def extract_markdown_links(text):
    # matches = re.findall(r"\[(.*?)\]\((.*?)\)", text) # My test
    matches = re.findall(r"(?<!!)\[([^\[\]]*)\]\(([^\(\)]*)\)", text)

    return matches


def split_nodes_image(old_nodes: list[TextNode]) -> list[TextNode]:
    return _split_nodes(old_nodes, extract_markdown_images, TextType.IMAGE, "!")


def split_nodes_link(old_nodes: list[TextNode]) -> list[TextNode]:
    return _split_nodes(old_nodes, extract_markdown_links, TextType.LINK)


def _split_nodes(
    old_nodes: list[TextNode],
    extractor: Callable[[str], list[tuple[str, str]]],
    text_type: TextType,
    prefix: str = "",
) -> list[TextNode]:
    new_nodes = []
    for node in old_nodes:
        if node.text_type != TextType.TEXT:
            new_nodes.append(node)
            continue
        matches = extractor(node.text)
        if len(matches) == 0:
            new_nodes.append(node)
            continue
        remaining = node.text
        for label, url in matches:
            sections = remaining.split(f"{prefix}[{label}]({url})", 1)
            if len(sections) != 2:
                raise ValueError("Invalid MarkDown syntax")
            if sections[0] != "":
                new_nodes.append(TextNode(sections[0], TextType.TEXT))
            new_nodes.append(TextNode(label, text_type, url))
            remaining = sections[1]
        if remaining != "":
            new_nodes.append(TextNode(remaining, TextType.TEXT))
    return new_nodes


def text_to_textnodes(text: str) -> list[TextNode]:
    nodes = [TextNode(text, TextType.TEXT)]

    for delimiter, text_type in DELIMITER_RULES:
        nodes = split_nodes_delimiter(nodes, delimiter, text_type)
    nodes = split_nodes_image(nodes)
    nodes = split_nodes_link(nodes)
    return nodes
