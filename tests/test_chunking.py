from docops.chunking import clean, chunk

def test_clean_removes_mdx_but_keeps_code():
    text = ('---\ntitle: My Page\n---\nimport Tabs from "x"\n\n'
            'See <APILink fn="mlflow.log_param" /> now.\n\n'
            '```python\nimport mlflow\n```\n')
    title, body = clean(text)
    assert title == "My Page"
    assert "import Tabs" not in body
    assert "`mlflow.log_param`" in body
    assert "import mlflow" in body

def test_title_falls_back_to_heading():
    assert clean("# Hello\n\nSome text")[0] == "Hello"

def test_chunks_respect_max_size():
    chunks = chunk("# A\n\n" + "word " * 1000)
    assert len(chunks) > 1
    assert all(len(c) <= 2000 for c in chunks)

def test_chunks_split_on_headings():
    text = "# A\n\n" + "a" * 150 + "\n## B\n\n" + "b" * 150
    assert len(chunk(text)) == 2