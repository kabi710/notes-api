import psycopg
import os
from flask import Blueprint, current_app, jsonify, request

from . import db

bp = Blueprint("api", __name__)

MAX_NOTE_LENGTH = 500


@bp.get("/health")
def health():
    return jsonify(status="ok")


@bp.get("/ready")
def ready():
    try:
        db.check_db(current_app.config)
    except psycopg.Error:
        current_app.logger.exception("Database readiness check failed")
        return jsonify(status="unavailable"), 503
    return jsonify(status="ready")


@bp.post("/notes")
def create_note():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="Request body must be a JSON object"), 400

    body = data.get("body")
    if not isinstance(body, str) or not body.strip():
        return jsonify(error="'body' must be a non-empty string"), 400

    body = body.strip()
    if len(body) > MAX_NOTE_LENGTH:
        return jsonify(error=f"'body' must be at most {MAX_NOTE_LENGTH} characters"), 400

    try:
        note = db.add_note(current_app.config, body)
    except psycopg.Error:
        current_app.logger.exception("Failed to save note")
        return jsonify(error="Database unavailable"), 503

    return jsonify(note), 200


@bp.get("/notes")
def get_notes():
    try:
        notes = db.list_notes(current_app.config)
    except psycopg.Error:
        current_app.logger.exception("Failed to list notes")
        return jsonify(error="Database unavailable"), 503

    return jsonify(notes)
