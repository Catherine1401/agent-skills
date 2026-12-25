import re
import unicodedata
import zipfile
from collections import Counter
from xml.etree import ElementTree

WORD_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


# Duyệt chữ theo thứ tự, bỏ nhánh Fallback vì nó lặp lại nội dung của text box
def walk(node, text_tags):
    fallback = "{http://schemas.openxmlformats.org/markup-compatibility/2006}Fallback"
    breaks = (WORD_NS + "p", WORD_NS + "br", WORD_NS + "tab")
    if node.tag == fallback:
        return
    if node.tag in text_tags:
        yield node.text or ""
    if node.tag in breaks:
        yield "\n"
    for child in node:
        yield from walk(child, text_tags)


def part_text(archive, part, tag="t"):
    root = ElementTree.fromstring(archive.read(part))
    return "".join(walk(root, (WORD_NS + tag,))).strip()


def body_text(docx_path):
    with zipfile.ZipFile(docx_path) as archive:
        return part_text(archive, "word/document.xml")


# Gom phần chữ nằm ngoài thân bài và phần chữ đã xóa còn lưu vết
def notes_text(docx_path):
    note_part = re.compile(r"word/(comments|footnotes|endnotes|header\d*|footer\d*)\.xml")
    with zipfile.ZipFile(docx_path) as archive:
        found = [(p, part_text(archive, p)) for p in archive.namelist() if note_part.fullmatch(p)]
        found.append(("tracked deletions", part_text(archive, "word/document.xml", "delText")))
    return "\n".join(f"=== {name}\n{text}" for name, text in found if text)


# Tìm URL viết dạng chữ; URL bị ngắt dòng chỉ lấy được phần đầu
def written_links(text):
    return sorted(set(re.findall(r"(?:https?://|www\.)[^\s<>\"')\]]+", text)))


# Trả về ký tự thiếu và ký tự thừa của bản đầu so với bản sau, không tính khoảng trắng
def diff_chars(actual, expected):
    def count(text):
        return Counter(c for c in unicodedata.normalize("NFC", text) if not c.isspace())

    left, right = count(actual), count(expected)
    return right - left, left - right
