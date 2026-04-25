"""
Pytest test suite for Data.gov.in MCP Server.
All tests use unittest.mock to mock HTTP requests — no real API key required.
"""
import json
import os
import pytest
from unittest.mock import patch, MagicMock
import requests

# Ensure the project root is on the path
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import clean_key, search_datasets, get_resource_data


# ---------------------------------------------------------------------------
# clean_key tests
# ---------------------------------------------------------------------------

def test_clean_key_basic():
    assert clean_key("State Name") == "state_name"

def test_clean_key_parens():
    assert clean_key("Total (2011)") == "total_2011"

def test_clean_key_special_chars():
    assert clean_key("A--B__C") == "a_b_c"

def test_clean_key_leading_trailing():
    assert clean_key("__value__") == "value"

def test_clean_key_numbers():
    assert clean_key("Col 1") == "col_1"


# ---------------------------------------------------------------------------
# search_datasets tests
# ---------------------------------------------------------------------------

def test_search_no_api_key(monkeypatch):
    monkeypatch.delenv("DATAGOVINDIA_API_KEY", raising=False)
    result = search_datasets("pollution")
    assert "Error" in result
    assert "DATAGOVINDIA_API_KEY" in result

def test_search_empty_query(monkeypatch):
    monkeypatch.setenv("DATAGOVINDIA_API_KEY", "test-key")
    result = search_datasets("")
    assert "Error" in result
    assert "empty" in result.lower()

def test_search_whitespace_query(monkeypatch):
    monkeypatch.setenv("DATAGOVINDIA_API_KEY", "test-key")
    result = search_datasets("   ")
    assert "Error" in result

def test_search_returns_results(monkeypatch):
    monkeypatch.setenv("DATAGOVINDIA_API_KEY", "test-key")

    mock_response = MagicMock()
    mock_response.raise_for_status = MagicMock()
    mock_response.json.return_value = {
        "records": [
            {
                "index_name": "abc123",
                "title": "Pollution Data",
                "desc": "Air quality data",
                "updated_date": "2024-01-01",
                "org_type": "Central",
                "source": "CPCB"
            }
        ]
    }

    with patch("requests.get", return_value=mock_response) as mock_get:
        result = search_datasets("pollution")

    parsed = json.loads(result)
    assert isinstance(parsed, list)
    assert len(parsed) == 1
    assert parsed[0]["id"] == "abc123"
    assert parsed[0]["title"] == "Pollution Data"
    assert "description" in parsed[0]

def test_search_fallback_triggered(monkeypatch):
    monkeypatch.setenv("DATAGOVINDIA_API_KEY", "test-key")

    empty_response = MagicMock()
    empty_response.raise_for_status = MagicMock()
    empty_response.json.return_value = {"records": []}

    fallback_response = MagicMock()
    fallback_response.raise_for_status = MagicMock()
    fallback_response.json.return_value = {
        "records": [
            {
                "index_name": "xyz789",
                "title": "Some Dataset",
                "desc": "Desc",
                "updated_date": "2024-01-01",
                "org_type": "State",
                "source": "Gov"
            }
        ]
    }

    with patch("requests.get", side_effect=[empty_response, fallback_response]) as mock_get:
        result = search_datasets("pollution")

    # Second call should use 'q' parameter (global search fallback)
    calls = mock_get.call_args_list
    assert len(calls) == 2
    second_call_params = calls[1][1].get("params") or calls[1][0][1]
    assert "q" in second_call_params

    parsed = json.loads(result)
    assert parsed[0]["id"] == "xyz789"

def test_search_no_results(monkeypatch):
    monkeypatch.setenv("DATAGOVINDIA_API_KEY", "test-key")

    mock_response = MagicMock()
    mock_response.raise_for_status = MagicMock()
    mock_response.json.return_value = {"records": []}

    with patch("requests.get", return_value=mock_response):
        result = search_datasets("xyznonexistent")

    assert "No datasets found" in result

def test_search_api_error(monkeypatch):
    monkeypatch.setenv("DATAGOVINDIA_API_KEY", "test-key")

    with patch("requests.get", side_effect=requests.RequestException("timeout")):
        result = search_datasets("pollution")

    assert "Error searching datasets" in result


# ---------------------------------------------------------------------------
# get_resource_data tests
# ---------------------------------------------------------------------------

def test_get_resource_data_no_api_key(monkeypatch):
    monkeypatch.delenv("DATAGOVINDIA_API_KEY", raising=False)
    result = get_resource_data("abc123")
    assert "Error" in result
    assert "DATAGOVINDIA_API_KEY" in result

def test_get_resource_data_empty_id(monkeypatch):
    monkeypatch.setenv("DATAGOVINDIA_API_KEY", "test-key")
    result = get_resource_data("")
    assert "Error" in result
    assert "empty" in result.lower()

def test_get_resource_data_invalid_id_slash(monkeypatch):
    monkeypatch.setenv("DATAGOVINDIA_API_KEY", "test-key")
    result = get_resource_data("../etc/passwd")
    assert "Error" in result
    assert "invalid" in result.lower()

def test_get_resource_data_invalid_id_query(monkeypatch):
    monkeypatch.setenv("DATAGOVINDIA_API_KEY", "test-key")
    result = get_resource_data("valid?api_key=stolen")
    assert "Error" in result

def test_get_resource_data_success(monkeypatch):
    monkeypatch.setenv("DATAGOVINDIA_API_KEY", "test-key")

    mock_response = MagicMock()
    mock_response.raise_for_status = MagicMock()
    mock_response.json.return_value = {
        "records": [
            {"State Name": "Maharashtra", "Total (2011)": "112372972"},
            {"State Name": "Delhi", "Total (2011)": "16787941"}
        ]
    }

    with patch("requests.get", return_value=mock_response):
        result = get_resource_data("abc123", limit=2)

    parsed = json.loads(result)
    assert isinstance(parsed, list)
    assert len(parsed) == 2
    # Keys should be snake_case
    assert "state_name" in parsed[0]
    assert "total_2011" in parsed[0]

def test_get_resource_data_not_found(monkeypatch):
    monkeypatch.setenv("DATAGOVINDIA_API_KEY", "test-key")

    mock_response = MagicMock()
    mock_response.raise_for_status = MagicMock()
    mock_response.json.return_value = {"records": []}

    with patch("requests.get", return_value=mock_response):
        result = get_resource_data("abc123")

    assert "No data records found" in result

def test_get_resource_data_limit_clamped_low(monkeypatch):
    monkeypatch.setenv("DATAGOVINDIA_API_KEY", "test-key")

    mock_response = MagicMock()
    mock_response.raise_for_status = MagicMock()
    mock_response.json.return_value = {"records": [{"col": "val"}]}

    with patch("requests.get", return_value=mock_response) as mock_get:
        get_resource_data("abc123", limit=0)

    params_used = mock_get.call_args[1]["params"]
    assert params_used["limit"] == 1

def test_get_resource_data_limit_clamped_high(monkeypatch):
    monkeypatch.setenv("DATAGOVINDIA_API_KEY", "test-key")

    mock_response = MagicMock()
    mock_response.raise_for_status = MagicMock()
    mock_response.json.return_value = {"records": [{"col": "val"}]}

    with patch("requests.get", return_value=mock_response) as mock_get:
        get_resource_data("abc123", limit=999)

    params_used = mock_get.call_args[1]["params"]
    assert params_used["limit"] == 100

def test_get_resource_data_api_error(monkeypatch):
    monkeypatch.setenv("DATAGOVINDIA_API_KEY", "test-key")

    with patch("requests.get", side_effect=requests.RequestException("connection error")):
        result = get_resource_data("abc123")

    assert "Error fetching resource data" in result
