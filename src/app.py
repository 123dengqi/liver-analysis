from __future__ import annotations

import math

import pandas as pd
from flask import Flask, jsonify, render_template, request, send_from_directory

from src.config import CONFIG
from src.i18n import normalize_lang
from src.services.dashboard import DashboardService


def create_app() -> Flask:
    app = Flask(__name__, template_folder="../templates", static_folder="../static")
    service = DashboardService(CONFIG)
    service.export_outputs()

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/api/dashboard")
    def dashboard():
        strategy = request.args.get("strategy", CONFIG.default_strategy)
        lang = normalize_lang(request.args.get("lang"))
        if strategy not in {"first", "latest", "all"}:
            return jsonify({"error": "strategy must be first, latest, or all"}), 400
        return jsonify(service.build(strategy, lang=lang))

    @app.get("/api/mediation")
    def mediation():
        path = CONFIG.output_dir / "mediation_results.csv"
        if not path.exists():
            return jsonify({"error": "mediation results not generated; run scripts/run_mediation.py"}), 404
        rows = pd.read_csv(path).to_dict(orient="records")
        clean = [{k: (None if isinstance(v, float) and math.isnan(v) else v) for k, v in row.items()} for row in rows]
        return jsonify({"rows": clean})

    @app.get("/downloads/<path:filename>")
    def downloads(filename: str):
        allowed = {
            "analysis_cohort_anonymized.csv", "medication_manual_review.csv",
            "table_polypharmacy.csv", "table_malnutrition.csv", "table_frailty.csv",
            "logistic_regression.csv", "logistic_full_model.csv", "comorbidity_extraction.csv",
            "整理后数据库.xlsx", "mediation_results.csv",
        }
        if filename not in allowed:
            return jsonify({"error": "file not available"}), 404
        return send_from_directory(CONFIG.output_dir, filename, as_attachment=True)

    @app.get("/health")
    def health():
        return {"status": "ok"}

    return app

