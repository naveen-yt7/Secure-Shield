import io
# pyrefly: ignore [missing-import]
import pytest
from PIL import Image

def test_api_health_endpoint(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ONLINE"

def test_api_scanner_status_endpoint(client):
    response = client.get("/api/scanner/status")
    assert response.status_code == 200
    data = response.json()
    assert "status_label" in data

def test_api_upload_clean_image_flow(client):
    img = Image.new("RGB", (50, 50), color="green")
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    buf.seek(0)

    response = client.post(
        "/api/uploads",
        files={"file": ("candidate_photo.jpg", buf, "image/jpeg")},
        data={"document_category": "photograph"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "SAFE"
    assert data["decision"] == "ALLOW"
    assert data["storage_zone"] == "trusted"
    assert data["risk_score"] <= 30
    assert len(data["timeline"]) > 0

    upload_id = data["id"]

    # Test report query
    report_res = client.get(f"/api/uploads/{upload_id}/report")
    assert report_res.status_code == 200
    report_data = report_res.json()
    assert report_data["id"] == upload_id
    assert "findings" in report_data

def test_api_upload_mismatched_file_flow(client):
    # Upload PDF bytes with .jpg extension
    pdf_bytes = io.BytesIO(b"%PDF-1.4\n1 0 obj<< /Type/Catalog /Pages 2 0 R>>endobj\ntrailer<</Root 1 0 R>>\n%%EOF")

    response = client.post(
        "/api/uploads",
        files={"file": ("spoofed_document.jpg", pdf_bytes, "image/jpeg")},
        data={"document_category": "certificate"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "QUARANTINED"
    assert data["storage_zone"] == "quarantine"
    assert data["risk_score"] >= 35

def test_api_admin_dashboard_stats(client):
    response = client.get("/api/admin/dashboard")
    assert response.status_code == 200
    data = response.json()
    assert "total_uploads" in data
    assert "safe_count" in data
    assert "quarantined_count" in data
    assert "status_distribution" in data
