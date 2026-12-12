from src.app import create_app


def test_dashboard_endpoint():
    app = create_app()
    client = app.test_client()
    response = client.get("/api/dashboard?strategy=first")
    assert response.status_code == 200
    payload = response.get_json()
    assert payload["summary"]["n"] > 0
    assert payload["meta"]["polypharmacy_definition"] == "出院药物种类≥5"
    assert payload["meta"]["malnutrition_definition"] == "RFH-NPT≥2"


def test_dashboard_english():
    app = create_app()
    client = app.test_client()
    response = client.get("/api/dashboard?strategy=all&lang=en")
    assert response.status_code == 200
    payload = response.get_json()
    assert payload["meta"]["lang"] == "en"
    assert "Polypharmacy" in payload["models"]["malnutrition"]["primary"]["term"]
    assert payload["meta"]["strategies"]["all"] == "All admissions (row-independent)"


def test_models_follow_supervisor_specification():
    app = create_app()
    payload = app.test_client().get("/api/dashboard?strategy=all").get_json()
    for key in ("malnutrition", "frailty"):
        model = payload["models"][key]
        terms = {row["term_key"] for row in model["full_terms"]}
        assert terms == {"polypharmacy", "age", "sex_male", "cci", "child_pugh_B", "child_pugh_C", "crp_log2"}
        assert len({row["n"] for row in model["nested"]}) == 1
        assert model["sensitivity"]


def test_invalid_strategy():
    app = create_app()
    response = app.test_client().get("/api/dashboard?strategy=bad")
    assert response.status_code == 400


def test_frontend_contains_interaction_controls():
    app = create_app()
    response = app.test_client().get("/")
    html = response.get_data(as_text=True)
    assert response.status_code == 200
    for marker in ("table-search", "strategy-feedback", "retry", "aria-selected", "skip-link", "lang-btn"):
        assert marker in html


def test_mediation_endpoint():
    app = create_app()
    payload = app.test_client().get("/api/mediation").get_json()
    keys = {row["key"] for row in payload["rows"]}
    assert {"A1_high_malnutrition_risk", "A1_frailty", "B1_frailty"} <= keys
    assert all(row["status"] == "ok" for row in payload["rows"])
    assert app.test_client().get("/downloads/mediation_results.csv").status_code == 200
