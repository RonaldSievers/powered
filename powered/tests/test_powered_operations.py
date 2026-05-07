import pytest
from unittest.mock import patch, MagicMock

from powered.operations import get_metrics_from_p1_meter, _http_handler
from powered.exceptions import MeterDataConnectionErrorException, MeterDataParsingException


def test_get_metrics_from_p1_meter(
    mocked_p1_meter, mocked_api_response, mocked_consume_metrics
):
    metrics = get_metrics_from_p1_meter(
        mocked_p1_meter, lambda endpoint: mocked_api_response
    )
    assert metrics == mocked_consume_metrics


def test_get_metrics_connection_error(mocked_p1_meter):
    def raising_handler(endpoint):
        raise ConnectionError("connection failed")

    with pytest.raises(MeterDataConnectionErrorException):
        get_metrics_from_p1_meter(mocked_p1_meter, raising_handler)


def test_get_metrics_parsing_error(mocked_p1_meter):
    with pytest.raises(MeterDataParsingException):
        get_metrics_from_p1_meter(mocked_p1_meter, lambda endpoint: {"unexpected": 1})


def test_get_metrics_default_http_handler(mocked_p1_meter, mocked_api_response, mocked_consume_metrics):
    mock_response = MagicMock()
    mock_response.json.return_value = mocked_api_response

    with patch("powered.operations.request", return_value=mock_response):
        metrics = get_metrics_from_p1_meter(mocked_p1_meter, None)

    assert metrics == mocked_consume_metrics


def test_http_handler(mocked_api_response):
    mock_response = MagicMock()
    mock_response.json.return_value = mocked_api_response

    with patch("powered.operations.request", return_value=mock_response) as mock_request:
        result = _http_handler("http://example.com/api/data")

    mock_request.assert_called_once_with("GET", "http://example.com/api/data")
    assert result == mocked_api_response
