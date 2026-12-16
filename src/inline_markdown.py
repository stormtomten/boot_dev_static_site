import re

from textnode import TextNode, TextType


def split_nodes_delimiter(old_nodes, delimiter, text_type):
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


def split_nodes_image(old_nodes):
    pass


def split_nodes_link(old_nodes):
    pass
