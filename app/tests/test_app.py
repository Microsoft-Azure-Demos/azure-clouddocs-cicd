
import io

import app.app as portal


def test_health_endpoint():
    response = portal.app.test_client().get("/health")

    assert response.status_code == 200
    assert response.json["status"] == "healthy"


def test_version_endpoint():
    response = portal.app.test_client().get("/version")

    assert response.status_code == 200
    assert "version" in response.json


def test_homepage(tmp_path, monkeypatch):
    monkeypatch.setattr(portal, "UPLOAD_FOLDER", tmp_path)

    response = portal.app.test_client().get("/")

    assert response.status_code == 200
    assert b"Document Management Portal" in response.data


def test_upload_document(tmp_path, monkeypatch):
    monkeypatch.setattr(portal, "UPLOAD_FOLDER", tmp_path)
    portal.app.config["UPLOAD_FOLDER"] = str(tmp_path)

    response = portal.app.test_client().post(
        "/upload",
        data={"file": (io.BytesIO(b"test document"), "test.txt")},
        content_type="multipart/form-data",
    )

    assert response.status_code == 302
    assert (tmp_path / "test.txt").exists()


def test_download_document(tmp_path, monkeypatch):
    monkeypatch.setattr(portal, "UPLOAD_FOLDER", tmp_path)
    portal.app.config["UPLOAD_FOLDER"] = str(tmp_path)

    (tmp_path / "test.txt").write_text("test document")

    response = portal.app.test_client().get("/download/test.txt")

    assert response.status_code == 200
    assert response.data == b"test document"
