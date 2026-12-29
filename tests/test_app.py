import json

import pytest

from app import MAX_MINUTES, calculate_fee, handler


@pytest.mark.parametrize(
    "minutes, fee",
    [
        (0, 0),
        (30, 0),
        (31, 40),
        (45, 40),
        (43, 40),
        (50, 40),
        (60, 40),
        (61, 80),
        (600, 300),
        (1440, 300),
        (1500, 340),
        (MAX_MINUTES, 9000),
    ],
)
def test_calculate_fee(minutes, fee):
    assert calculate_fee(minutes) == fee


@pytest.mark.parametrize("minutes", [-1, MAX_MINUTES + 1])
def test_invalid_duration_rejected(minutes):
    with pytest.raises(ValueError):
        calculate_fee(minutes)


def call(path, params=None):
    return handler({"rawPath": path, "queryStringParameters": params}, None)


def test_health_reports_version(monkeypatch):
    monkeypatch.setenv("APP_VERSION", "abc123")
    response = call("/health")

    assert response["statusCode"] == 200
    assert json.loads(response["body"]) == {
        "status": "ok",
        "version": "abc123",
    }


def test_quote():
    response = call("/api/quote", {"minutes": "95"})

    assert response["statusCode"] == 200
    assert json.loads(response["body"]) == {
        "minutes": 95,
        "fee": 80,
        "currency": "INR",
    }


@pytest.mark.parametrize("params", [None, {"minutes": "abc"}, {"minutes": "-5"}])
def test_quote_bad_input(params):
    assert call("/api/quote", params)["statusCode"] == 400


def test_home_and_not_found():
    assert call("/")["statusCode"] == 200
    assert call("/nope")["statusCode"] == 404
