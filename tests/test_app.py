from concurrent.futures import ThreadPoolExecutor

import pytest

from app import create_app


@pytest.fixture
def db(tmp_path):
    return str(tmp_path / "test.db")


def test_lists_seeded_items(db):
    items = create_app(db).test_client().get("/items").get_json()
    assert len(items) == 6
    assert all(item["votes"] == 0 for item in items)


def test_vote_is_saved_after_restart(db):
    assert create_app(db).test_client().post("/items/2/vote").get_json()["votes"] == 1
    items = create_app(db).test_client().get("/items").get_json()
    assert len(items) == 6
    assert (items[0]["id"], items[0]["votes"]) == (2, 1)


@pytest.mark.parametrize("item_id", ["999", "0", "-1", "abc", "99999999999999999999"])
def test_unknown_item_returns_404(db, item_id):
    response = create_app(db).test_client().post(f"/items/{item_id}/vote")
    assert response.status_code == 404
    assert response.get_json() == {"error": "Item not found"}


def test_concurrent_votes_are_all_counted(db):
    app = create_app(db)
    with ThreadPoolExecutor(20) as pool:
        codes = list(pool.map(lambda _: app.test_client().post("/items/1/vote").status_code, range(200)))
    assert codes == [200] * 200
    assert app.test_client().get("/items").get_json()[0]["votes"] == 200
