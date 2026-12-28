import json

import pytest

from app import calculate_fee, handler


@pytest.mark.parametrize(
    "minutes, fee",
    [(0, 0), (30, 0), (31, 40), (60, 40), (61, 80), (600, 300), (1440, 300), (1500, 340)],
)
def test_calculate_fee(minutes, fee):
    assert calculate_fee(minutes) == fee


def test_negative_minutes_rejected():
    with pytest.raises(ValueError):
        calculate_fee(-1)


def call(path, params=None):
    return handler({"rawPath": path, "queryStringParameters": params}, None)


def test_health_reports_version(monkeypatch):
    monkeypatch.setenv("APP_VERSION", "abc123")
    response = call("/health")
    assert response["statusCode"] == 200
    assert json.loads(response["body"]) == {"status": "ok", "version": "abc123"}


def test_simulated_failure(monkeypatch):
    monkeypatch.setenv("SIMULATE_FAILURE", "true")
    assert call("/health")["statusCode"] == 500


def test_quote():
    assert json.loads(call("/api/quote", {"minutes": "95"})["body"])["fee"] == 80


@pytest.mark.parametrize("params", [None, {"minutes": "abc"}, {"minutes": "-5"}])
def test_quote_bad_input(params):
    assert call("/api/quote", params)["statusCode"] == 400


def test_home_and_not_found():
    assert call("/")["statusCode"] == 200
    assert call("/nope")["statusCode"] == 404
