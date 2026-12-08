import io
import zipfile
from fastapi.testclient import TestClient
from PIL import Image
import fitz
import main

client = TestClient(main.app)

def pdf_bytes(labels=("PAGE ONE", "PAGE TWO", "PAGE THREE")):
    doc = fitz.open()
    for label in labels:
        page = doc.new_page()
        page.insert_text((72, 72), label)
    data = doc.tobytes()
    doc.close()
    return data

def page_count(data):
    doc = fitz.open(stream=data, filetype="pdf")
    count = doc.page_count
    doc.close()
    return count

def test_health_and_root():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["ok"] is True
    assert r.json()["version"] == "1.10.1"
    assert client.get("/").status_code == 200

def test_delete_pages_really_removes_page():
    r = client.post("/pdf-pages", files={"file": ("sample.pdf", pdf_bytes(), "application/pdf")}, data={"operation": "delete", "pages": "[2]"})
    assert r.status_code == 200, r.text
    assert page_count(r.content) == 2
    doc = fitz.open(stream=r.content, filetype="pdf")
    text = " ".join(p.get_text() for p in doc)
    doc.close()
    assert "PAGE ONE" in text and "PAGE THREE" in text and "PAGE TWO" not in text

def test_extract_pages():
    r = client.post("/pdf-pages", files={"file": ("sample.pdf", pdf_bytes(), "application/pdf")}, data={"operation": "extract", "pages": "[3,1]"})
    assert r.status_code == 200, r.text
    assert page_count(r.content) == 2

def test_split_pages_zip():
    r = client.post("/pdf-pages", files={"file": ("sample.pdf", pdf_bytes(), "application/pdf")}, data={"operation": "split", "pages": "[1,3]"})
    assert r.status_code == 200, r.text
    with zipfile.ZipFile(io.BytesIO(r.content)) as z:
        assert len(z.namelist()) == 2
        assert all(page_count(z.read(n)) == 1 for n in z.namelist())

def test_rotate_page():
    r = client.post("/pdf-pages", files={"file": ("sample.pdf", pdf_bytes(), "application/pdf")}, data={"operation": "rotate", "pages": "[1]", "rotation": "90"})
    assert r.status_code == 200, r.text
    doc = fitz.open(stream=r.content, filetype="pdf")
    assert doc[0].rotation == 90
    doc.close()

def test_rearrange_order():
    order = '[{"file_index":0,"page":3},{"file_index":0,"page":1}]'
    r = client.post("/rearrange-pdf", files=[("files", ("sample.pdf", pdf_bytes(), "application/pdf"))], data={"order": order})
    assert r.status_code == 200, r.text
    doc = fitz.open(stream=r.content, filetype="pdf")
    assert doc.page_count == 2
    assert "PAGE THREE" in doc[0].get_text() and "PAGE ONE" in doc[1].get_text()
    doc.close()

def test_merge_two_pdfs():
    r = client.post("/merge-pdf", files=[("files", ("a.pdf", pdf_bytes(("A",)), "application/pdf")), ("files", ("b.pdf", pdf_bytes(("B",)), "application/pdf"))])
    assert r.status_code == 200, r.text
    assert page_count(r.content) == 2

def test_editor_export():
    r = client.post("/pdf-editor-export", files={"file": ("edited.pdf", pdf_bytes(("EDITED",)), "application/pdf")})
    assert r.status_code == 200, r.text
    assert page_count(r.content) == 1

def test_jpg_to_pdf_and_pdf_to_jpg():
    im = Image.new("RGB", (120, 80), "white")
    b = io.BytesIO(); im.save(b, format="JPEG")
    r = client.post("/jpg-to-pdf", files=[("files", ("image.jpg", b.getvalue(), "image/jpeg"))])
    assert r.status_code == 200, r.text
    assert page_count(r.content) == 1
    r2 = client.post("/pdf-to-jpg", files={"file": ("sample.pdf", r.content, "application/pdf")})
    assert r2.status_code == 200, r2.text
    with zipfile.ZipFile(io.BytesIO(r2.content)) as z: assert len(z.namelist()) == 1

def test_image_compression():
    im = Image.new("RGB", (100, 100), "red")
    b = io.BytesIO(); im.save(b, format="JPEG", quality=95)
    r = client.post("/compress-jpeg", files={"file": ("image.jpg", b.getvalue(), "image/jpeg")}, data={"mode":"normal"})
    assert r.status_code == 200, r.text
    Image.open(io.BytesIO(r.content)).verify()

def test_pdf_compression_endpoint_requires_ghostscript():
    r = client.post("/compress", files={"file": ("sample.pdf", pdf_bytes(), "application/pdf")}, data={"mode":"normal"})
    assert r.status_code in (200, 503), r.text
    if r.status_code == 200: assert r.content.startswith(b"%PDF-")
