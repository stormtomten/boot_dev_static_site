from enum import Enum

from htmlnode import ParentNode
from inline_markdown import text_to_textnodes
from textnode import TextNode, TextType, text_node_to_html_node


class BlockType(Enum):
    PARAGRAPH = 1
    HEADING = 2
    CODE = 3
    QUOTE = 4
    UNORDERED_LIST = 5
    ORDERED_LIST = 6


def markdown_to_blocks(markdown: str) -> list[str]:
    return [block.strip() for block in markdown.split("\n\n") if block.strip()]


def block_to_block_type(block: str) -> BlockType:
    lines = block.split("\n")

    if lines[0].startswith(tuple("#" * n + " " for n in range(1, 7))):
        return BlockType.HEADING

    if len(lines) > 1 and lines[0].startswith("```") and lines[-1].startswith("```"):
        return BlockType.CODE

    if all(line.startswith(">") for line in lines):
        return BlockType.QUOTE

    if all(line.startswith("- ") for line in lines):
        return BlockType.UNORDERED_LIST

    if all(line.startswith(f"{i}. ") for i, line in enumerate(lines, 1)):
        return BlockType.ORDERED_LIST

    return BlockType.PARAGRAPH


def _text_to_children(text: str) -> list:
    return [text_node_to_html_node(node) for node in text_to_textnodes(text)]


def _paragraph_to_html_node(block: str) -> ParentNode:
    text = block.replace("\n", " ")
    return ParentNode("p", _text_to_children(text))


def _heading_to_html_node(block: str) -> ParentNode:
    level = len(block.split(" ", 1)[0])
    content = block[level + 1 :]
    return ParentNode(f"h{level}", _text_to_children(content))


def _code_to_html_node(block: str) -> ParentNode:
    # Drop the opening "```\n" and closing "```", keeping the trailing newline.
    text = block[4:-3]
    code = ParentNode(
        "code", [text_node_to_html_node(TextNode(text, TextType.TEXT))]
    )
    return ParentNode("pre", [code])


def _quote_to_html_node(block: str) -> ParentNode:
    lines = [line.removeprefix(">").strip() for line in block.split("\n")]
    return ParentNode("blockquote", _text_to_children(" ".join(lines)))


def _list_to_html_node(block: str, tag: str, marker: str) -> ParentNode:
    items = []
    for line in block.split("\n"):
        content = line.removeprefix(marker)
        items.append(ParentNode("li", _text_to_children(content)))
    return ParentNode(tag, items)


def _ordered_list_to_html_node(block: str) -> ParentNode:
    items = []
    for line in block.split("\n"):
        content = line.split(". ", 1)[1]
        items.append(ParentNode("li", _text_to_children(content)))
    return ParentNode("ol", items)


def markdown_to_html_node(markdown: str) -> ParentNode:
    blocks = markdown_to_blocks(markdown)
    children = []
    for block in blocks:
        block_type = block_to_block_type(block)
        if block_type == BlockType.PARAGRAPH:
            children.append(_paragraph_to_html_node(block))
        elif block_type == BlockType.HEADING:
            children.append(_heading_to_html_node(block))
        elif block_type == BlockType.CODE:
            children.append(_code_to_html_node(block))
        elif block_type == BlockType.QUOTE:
            children.append(_quote_to_html_node(block))
        elif block_type == BlockType.UNORDERED_LIST:
            children.append(_list_to_html_node(block, "ul", "- "))
        elif block_type == BlockType.ORDERED_LIST:
            children.append(_ordered_list_to_html_node(block))
        else:
            raise ValueError(f"Unknown block type: {block_type}")
    return ParentNode("div", children)
