"""Read annotated Markdown documents and split them into chunks."""
from __future__ import annotations

import glob
import os

import yaml

MAX_CHARS = 1200  # long sections are split further by paragraphs


def parse_document(path: str) -> tuple[dict, str]:
    """Split a Markdown file into (front-matter metadata, body)."""
    with open(path, encoding="utf-8") as f:
        text = f.read()
    if not text.startswith("---"):
        raise ValueError(f"{path}: missing YAML front matter")
    _, front, body = text.split("---", 2)
    meta = yaml.safe_load(front)
    for key in ("doc_id", "title", "topic"):
        if key not in meta:
            raise ValueError(f"{path}: front matter has no '{key}'")
    return meta, body.strip()


def split_sections(body: str) -> list[tuple[str, str]]:
    """Split the body by '## ' headings (ignores headings inside ``` code blocks)."""
    sections, current_title, buf, in_code = [], "Introduction", [], False
    for line in body.splitlines():
        if line.strip().startswith("```"):
            in_code = not in_code
        if not in_code and line.startswith("## "):
            if "".join(buf).strip():
                sections.append((current_title, "\n".join(buf).strip()))
            current_title, buf = line[3:].strip(), []
        elif not in_code and line.startswith("# "):
            continue  # document title is already in metadata
        else:
            buf.append(line)
    if "".join(buf).strip():
        sections.append((current_title, "\n".join(buf).strip()))
    return sections


def split_long(text: str, max_chars: int = MAX_CHARS) -> list[str]:
    if len(text) <= max_chars:
        return [text]
    parts, buf = [], ""
    for para in text.split("\n\n"):
        if buf and len(buf) + len(para) > max_chars:
            parts.append(buf.strip())
            buf = ""
        buf += para + "\n\n"
    if buf.strip():
        parts.append(buf.strip())
    return parts


def load_chunks(data_dir: str) -> list[dict]:
    chunks: list[dict] = []
    for path in sorted(glob.glob(os.path.join(data_dir, "*.md"))):
        meta, body = parse_document(path)
        idx = 0
        for section, text in split_sections(body):
            for part in split_long(text):
                # Title + section go into the chunk text: this improves embedding quality
                content = f"{meta['title']} — {section}\n\n{part}"
                chunks.append({
                    "doc_id": meta["doc_id"],
                    "chunk_index": idx,
                    "title": meta["title"],
                    "section": section,
                    "topic": meta["topic"],
                    "level": meta.get("level", ""),
                    "tags": list(meta.get("tags", [])),
                    "source": meta.get("source", ""),
                    "content": content,
                })
                idx += 1
    return chunks
