import json
import logging

from notes_api.logging_config import JsonFormatter


def _record(message="hello", **extra):
    record = logging.LogRecord("notes_api", logging.INFO, __file__, 1, message, None, None)
    for key, value in extra.items():
        setattr(record, key, value)
    return record


def test_output_is_one_line_of_valid_json():
    line = JsonFormatter().format(_record("hello"))
    data = json.loads(line)
    assert data["level"] == "INFO"
    assert data["message"] == "hello"
    assert "\n" not in line


def test_extra_fields_are_included():
    data = json.loads(JsonFormatter().format(_record("request", method="GET", status=200)))
    assert data["method"] == "GET"
    assert data["status"] == 200


def test_newlines_in_values_cannot_fake_extra_log_lines():
    line = JsonFormatter().format(_record("request", path='/a\n{"level": "FAKE"}'))
    assert "\n" not in line
    assert json.loads(line)["path"].startswith("/a")


def test_each_request_writes_a_json_log_line(client, caplog):
    with caplog.at_level(logging.INFO, logger="notes_api"):
        client.get("/health")

    assert any(
        record.getMessage() == "request" and record.path == "/health" and record.status == 200
        for record in caplog.records
    )
