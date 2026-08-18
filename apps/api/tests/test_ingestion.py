from app.ingestion import SourceJob, clean_html, content_hash
def test_html_cleaning(): assert clean_html("<p>Hello <strong>world</strong></p>")=="Hello world"
def test_content_hash_is_stable():
    job=SourceJob("1","ML Engineer","London","<p>Build models</p>","https://example.com",None)
    assert content_hash("Example",job)==content_hash("Example",job)
    assert content_hash("Other",job)!=content_hash("Example",job)
