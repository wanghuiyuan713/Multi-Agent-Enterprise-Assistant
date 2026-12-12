from app.knowledge_base import split_text

def test_split_text_returns_chunks():
    text = "测试内容。" * 500
    chunks = split_text(text, chunk_size=200, overlap=20)
    assert len(chunks) > 1
    assert all(chunks)

def test_split_text_empty():
    assert split_text("   \n") == []
