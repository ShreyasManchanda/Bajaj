from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_full_spec_example_behavior() -> None:
    payload = {
        "data": [
            "A->B",
            "A->C",
            "B->D",
            "C->E",
            "E->F",
            "X->Y",
            "Y->Z",
            "Z->X",
            "P->Q",
            "Q->R",
            "G->H",
            "G->H",
            "G->I",
            "hello",
            "1->2",
            "A->",
        ]
    }
    response = client.post("/bfhl", json=payload)
    assert response.status_code == 200
    body = response.json()

    assert body["invalid_entries"] == ["hello", "1->2", "A->"]
    assert body["duplicate_edges"] == ["G->H"]
    assert body["summary"] == {
        "total_trees": 3,
        "total_cycles": 1,
        "largest_tree_root": "A",
    }


def test_pure_cycle_uses_lex_smallest_root() -> None:
    response = client.post("/bfhl", json={"data": ["X->Y", "Y->Z", "Z->X"]})
    assert response.status_code == 200
    hierarchy = response.json()["hierarchies"][0]
    assert hierarchy == {"root": "X", "tree": {}, "has_cycle": True}


def test_multi_parent_uses_first_parent_only() -> None:
    response = client.post("/bfhl", json={"data": ["A->D", "B->D", "A->B"]})
    assert response.status_code == 200
    hierarchies = response.json()["hierarchies"]
    assert hierarchies[0]["root"] == "A"
    assert hierarchies[0]["tree"] == {"A": {"D": {}, "B": {}}}


def test_empty_and_self_loop_are_invalid_entries() -> None:
    response = client.post("/bfhl", json={"data": ["", "   ", "A->A", "A->B"]})
    assert response.status_code == 200
    body = response.json()
    assert body["invalid_entries"] == ["", "", "A->A"]
    assert body["summary"]["total_trees"] == 1


def test_largest_tree_root_tie_breaker_is_lex_smallest() -> None:
    response = client.post("/bfhl", json={"data": ["A->B", "C->D"]})
    assert response.status_code == 200
    assert response.json()["summary"]["largest_tree_root"] == "A"


def test_rejects_too_many_entries() -> None:
    many_entries = ["A->B"] * 101
    response = client.post("/bfhl", json={"data": many_entries})
    assert response.status_code == 422
