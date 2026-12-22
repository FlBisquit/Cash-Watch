def test_like_only_once(client, make_user, make_post):
    anna = make_user("anna")
    post = make_post(anna)
    client.post(f"/posts/{post['id']}/like", headers=anna)
    response = client.post(f"/posts/{post['id']}/like", headers=anna)
    assert response.json()["likes_count"] == 1


def test_reply_goes_to_root_and_delete(client, make_user, make_post):
    anna, boris = make_user("anna"), make_user("boris")
    url = f"/posts/{make_post(anna)['id']}/comments"
    root = client.post(url, json={"content": "1"}, headers=boris).json()
    reply = client.post(url, json={"content": "2", "parent_id": root["id"]}, headers=anna).json()
    second = client.post(url, json={"content": "3", "parent_id": reply["id"]}, headers=boris).json()
    assert second["parent_id"] == root["id"]
    assert len(client.get(url, headers=anna).json()[0]["replies"]) == 2

    assert client.delete(f"/comments/{reply['id']}", headers=boris).status_code == 403
    assert client.delete(f"/comments/{root['id']}", headers=anna).status_code == 200


def test_upload_image(client, make_user, monkeypatch, tmp_path):
    monkeypatch.setattr("backend.routes.uploads.UPLOAD_DIR", tmp_path)
    anna = make_user("anna")
    png = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
    files = {"file": ("a.png", png, "image/png")}
    name = client.post("/uploads/image", files=files, headers=anna).json()["filename"]
    assert (tmp_path / name).exists()

    files = {"file": ("a.txt", b"data", "text/plain")}
    assert client.post("/uploads/image", files=files, headers=anna).status_code == 400


def test_upload_rejects_spoofed_content_type(client, make_user):
    anna = make_user("anna")
    files = {"file": ("a.png", b"this is not a png", "image/png")}
    response = client.post("/uploads/image", files=files, headers=anna)
    assert response.status_code == 400
    assert "формату изображения" in response.json()["detail"]
