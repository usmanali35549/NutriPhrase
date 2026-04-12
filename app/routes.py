from flask import request, jsonify, render_template
from core.pipeline import run_pipeline
from services.db import get_history

def register_routes(app):
    @app.route("/")
    def home():
        return render_template("index.html")

    @app.route("/nutriplus")
    def nutriplus():
        return render_template("nutriplus.html")

    @app.route("/recipes")
    def recipes():
        return render_template("recipes.html")

    @app.route("/recommend", methods=["POST"])
    def recommend():
        try:
            data = request.json or {}
            journal = data.get("journal", "")
            result = run_pipeline(journal)
            return jsonify(result)
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    @app.route("/history")
    def history():
        try:
            return jsonify(get_history())
        except:
            return jsonify([])