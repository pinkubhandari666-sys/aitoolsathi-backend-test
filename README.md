# AIToolSathi Backend Test Repository

Standalone test/deployment package for the AIToolSathi API, extracted from the supplied `AIToolSathi_Backend_Integration_v1.10.1_Audited_Fixed.zip`. It does not contain or modify the Netlify website.

**API version:** 1.10.1  
**Main app:** `main.py`  
**Runtime:** Python 3.11 + Ghostscript (Docker)

## Included API routes

- `GET /` and `GET /health`
- `POST /compress` (Ghostscript PDF compression)
- `POST /compress-jpeg` and `POST /compress-image`
- `POST /merge-pdf`
- `POST /jpg-to-pdf` and `POST /pdf-to-jpg`
- `POST /rearrange-pdf`
- `POST /pdf-pages` (extract, split, delete, rotate)
- `POST /pdf-editor-export`

## Run automated API tests

Install the API dependencies and test dependencies, then run the included smoke tests:

```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt
pytest -q
```

The tests create sample PDFs/images and verify that delete really removes the selected page, extraction/splitting/reordering/rotation produce the expected page output, and conversion/export endpoints return valid files. PDF compression is checked for a valid result or the expected missing-Ghostscript response.

## Run locally (Windows PowerShell)

1. Install Docker Desktop, then open PowerShell in this repository folder.
2. Build: `docker build -t aitoolsathi-backend-test .`
3. Run: `docker run --rm -p 10000:10000 -e ALLOWED_ORIGINS=http://localhost:3000,https://aitoolsathi.in,https://www.aitoolsathi.in aitoolsathi-backend-test`
4. Open `http://localhost:10000/health` and `http://localhost:10000/docs`.

The health response should show `ok: true`, `version: "1.10.1"`, and `ghostscript: true`.

## Deploy as a separate Render service

1. Create a **new, separate GitHub repository** named `aitoolsathi-backend-test`.
2. Upload the contents of this folder to the repository root (not the enclosing folder).
3. In Render, choose **New + → Blueprint** and select this new repository.
4. Review the service name `aitoolsathi-backend-test`, then deploy. Do not connect this test service to the live website yet.
5. After deploy, check `https://YOUR-RENDER-SERVICE.onrender.com/health` and `/docs`.

`render.yaml` allows the current AIToolSathi domains for CORS, but no production frontend change is made by this package.

## Manual functional test checklist

Use `/docs` to upload sample files and verify the downloaded output itself, not just a success message:

- [ ] Health reports version 1.10.1 and Ghostscript available.
- [ ] Compress: output is a valid PDF; compare actual byte size with input.
- [ ] Delete pages: output page count decreases by exactly the selected count and remaining pages are correct.
- [ ] Extract pages: output contains only selected pages.
- [ ] Split pages: ZIP contains one PDF per selected page.
- [ ] Rotate: selected page rotation changes.
- [ ] Rearrange: output page order matches submitted sequence.
- [ ] Merge: output contains pages from both input PDFs.
- [ ] JPG to PDF and PDF to JPG: output opens and has expected pages/images.
- [ ] PDF editor export: output opens and retains the supplied pages.
- [ ] Image compression: output opens and response size/format are sensible.

## Important notes

- This is a separate test backend. Do not replace the production Render service until all functional tests pass.
- Target KB is a requested maximum, not guaranteed for every input; check the `X-Target-Reached` header where applicable.
- The source README contained an outdated `v1.7.0` label; this repository README uses the FastAPI application's declared `1.10.1` version.
- No live GitHub repository or Render service is created by preparing this ZIP. You must create/connect the new repository and authorize deployment in your accounts.
