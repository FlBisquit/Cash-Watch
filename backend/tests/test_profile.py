def test_update_profile(client, make_user):
    anna = make_user("anna")
    response = client.put("/profile", json={"description": "Привет"}, headers=anna)
    assert response.json()["description"] == "Привет"


def test_birth_date_in_future(client, make_user):
    anna = make_user("anna")
    response = client.put("/profile", json={"birth_date": "2999-01-01"}, headers=anna)
    assert response.status_code == 400


def test_other_profile_hides_email_and_paid_text(client, make_user, make_post):
    anna, boris = make_user("anna"), make_user("boris")
    post = make_post(anna, price=100)
    data = client.get(f"/users/{post['author_id']}/profile", headers=boris).json()
    assert data["email"] is None
    assert data["posts"][0]["is_locked"] is True
    assert data["posts"][0]["content"] == ""
