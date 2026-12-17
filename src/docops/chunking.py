import re

def clean(text):
    title = ""
    front = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if front:
        found = re.search(r"^title:\s*(.+)$", front.group(1), re.M)
        title = found.group(1).strip("\"' ") if found else ""
        text = text[front.end():]

    lines, in_code = [], False
    for line in text.split("\n"):
        if line.lstrip().startswith("```"):
            in_code = not in_code
        # drop MDX imports and JSX tags, but never inside code blocks
        elif not in_code:
            line = re.sub(r'<APILink fn="([^"]+)"[^>]*/>', r"`\1`", line)
            # drop MDX imports and JSX tags, but never inside code blocks
            if re.match(r"\s*(import |export |</?[A-Za-z])", line):
                continue
        lines.append(line)
        body = "\n".join(lines)
    if not title:
        heading = re.search(r"^# (.+)$", body, re.M)
        title = heading.group(1).strip() if heading else ""
    return title, body

def split_sections(text):
    sections, current, in_code = [], [], False
    for line in text.split("\n"):
        if line.lstrip().startswith("```"):
            in_code = not in_code
        if not in_code and re.match(r"#{1,3} ", line) and current:
            sections.append("\n".join(current))
            current = []
        current.append(line)
    sections.append("\n".join(current))
    return sections

def chunk(text, max_chars=2000):
    chunks = []
    for section in split_sections(text):
        buf = ""
        for para in section.split("\n\n"):
            if buf and len(buf) + len(para) > max_chars:
                chunks.append(buf.strip())
                buf = ""
            buf += para + "\n\n"
            while len(buf) > max_chars:  # a single oversized paragraph
                chunks.append(buf[:max_chars].strip())
                buf = buf[max_chars:]
        chunks.append(buf.strip())
    return [c for c in chunks if len(c) > 100]