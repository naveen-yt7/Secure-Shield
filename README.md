
# SECUREFILE SHIELD
## Zero-Trust Malicious File Detection & Secure Upload Gateway

**All-India College Cybersecurity Hackathon 2026**

---

## Quick Start
<<<<<<< HEAD
# SECUREFILE SHIELD
## Zero-Trust Malicious File Detection & Secure Upload Gateway

**All-India College Cybersecurity Hackathon 2026**

---

## Quick Start

```bash
# Backend
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Frontend (new terminal)
cd frontend
npm install
npm run dev
```

Open: http://localhost:5173

Default admin: `admin` / `SecureShield2024!`

---

## Architecture

Every uploaded file passes through a 5-stage Zero-Trust pipeline BEFORE entering trusted storage:

1. **File Identity Validation** - magic bytes vs claimed extension/MIME
2. **Structural Analysis** - PDF object tree, DOCX ZIP inspection, image pixel decode
3. **Malware Scanner** - ClamAV (degrades gracefully if offline)
4. **Risk Scoring** - 0-100 deterministic score with rule contributions
5. **Policy Decision** - ALLOW / QUARANTINE / BLOCK

Storage zones:
- `storage/quarantine/` - all uploads land here first
- `storage/trusted/` - ONLY clean+sanitized files move here

---

## Security Rules

| Rule ID | Trigger | Score |
|---|---|---|
| RULE_IDENTITY_MISMATCH | Magic bytes != extension/MIME | +35 (CRITICAL) |
| RULE_EXTENSION_UNSUPPORTED | File type not in allow-list | +35 (CRITICAL) |
| RULE_PDF_ACTIVE_CONTENT_JS | /JavaScript in PDF stream | +35 (CRITICAL) |
| RULE_PDF_OPENACTION | /OpenAction auto-execute | +35 (CRITICAL) |
| RULE_PDF_LAUNCH_ACTION | /Launch action present | +35 (CRITICAL) |
| RULE_DOCX_MACRO_PRESENT | vbaProject.bin detected | +35 (CRITICAL) |
| RULE_DOCX_OLE_EMBEDDED | OLE compound document | +25 (HIGH) |
| RULE_IMAGE_DECOMPRESSION_BOMB | >50 megapixel image | +25 (HIGH) |
| RULE_STRUCTURAL_INVALID | File fails format decode | +15 (MEDIUM) |

---

## Risk Thresholds

- 0-30 LOW: ALLOW -> sanitize -> trusted storage
- 31-60 MEDIUM: QUARANTINE
- 61-80 HIGH: QUARANTINE  
- 81-100 CRITICAL: BLOCK (delete from quarantine)

---

## Test Suite (23 Tests, All Passing)

```bash
cd backend
python -m pytest tests/ -v
```

Critical invariant test proves: **suspicious files NEVER reach trusted storage**

---

## Demo Mode - 7 Test Fixtures

| Fixture | Description | Expected |
|---|---|---|
| fixture_clean_jpg | Legitimate JPEG photo | SAFE / trusted |
| fixture_clean_pdf | Legitimate PDF document | SAFE / trusted |
| fixture_spoofed_jpg | PDF renamed to .jpg | QUARANTINED |
| fixture_pdf_js | PDF with /JavaScript | BLOCKED |
| fixture_pdf_openaction | PDF with /OpenAction | BLOCKED |
| fixture_docx_macro | DOCX with VBA macro | BLOCKED |
| fixture_decompression_bomb | Oversized image | QUARANTINED |

---

## Threat Model - What We Detect

- Extension spoofing (magic byte mismatch)
- PDF embedded JavaScript / auto-execute actions
- Office macro documents (VBA)
- Decompression bombs (image pixel explosion)
- Path traversal in filenames
- Structurally corrupt/truncated files
- MIME type forgery

## Honest Limitations

- No signature-based AV without ClamAV daemon
- No deep binary disassembly/emulation
- No steganographic payload detection
- Proof-of-concept: not production-hardened

---

## Technical Stack

- Frontend: React 18 + TypeScript + Vite + TailwindCSS + Recharts
- Backend: FastAPI + Python 3.12 + SQLAlchemy (SQLite)
- Analysis: puremagic, filetype, Pillow, pypdf, python-docx
- Auth: JWT + bcrypt
- Optional: ClamAV antivirus daemon

---

## API Endpoints

```
POST /api/auth/login
POST /api/uploads/           # Zero-Trust file upload
GET  /api/admin/uploads      # SOC event feed
GET  /api/admin/audit-logs   # Immutable forensic log
GET  /api/demo/fixtures      # Test fixture definitions
POST /api/demo/run/{id}      # Run single test fixture
GET  /api/health/            # System health + ClamAV status
```

---

*Built for the All-India College Cybersecurity Hackathon 2026*
=======
# Secure-Shield
Secure Shield – Server Based Security Project
>>>>>>> 00ed27ff35aac6edfcbb6634aa32843a73fd0013
