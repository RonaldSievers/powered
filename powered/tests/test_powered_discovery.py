import pytest
from unittest.mock import patch, MagicMock

from zeroconf import ServiceInfo
from powered.model import P1_meter
from powered.discovery import (
    discover_p1_meter,
    _to_ascii,
    _poll_for_services,
    HWEnergyListener,
    services_catalogue,
    TIMEOUT_IN_SECONDS,
)


def test_discover_service(
    mocked_service_info: ServiceInfo, mocked_p1_meter: P1_meter
) -> None:
    device = discover_p1_meter(polling_function=lambda: mocked_service_info)
    assert device == mocked_p1_meter


def test_discover_no_service() -> None:
    device = discover_p1_meter(polling_function=lambda: None)
    assert device is None


def test_discover_no_props() -> None:
    mock_service = MagicMock()
    mock_service.properties = {}
    device = discover_p1_meter(polling_function=lambda: mock_service)
    assert device is None


def test_discover_uses_zeroconf_when_no_polling_function(
    mocked_service_info: ServiceInfo, mocked_p1_meter: P1_meter
) -> None:
    with patch("powered.discovery.Zeroconf"), \
         patch("powered.discovery.ServiceBrowser"), \
         patch("powered.discovery._poll_for_services", return_value=mocked_service_info):
        device = discover_p1_meter(polling_function=None)
    assert device == mocked_p1_meter


def test_to_ascii_none() -> None:
    assert _to_ascii(None) == ""


def test_to_ascii_bytes() -> None:
    assert _to_ascii(b"hello") == "hello"


def test_to_ascii_string() -> None:
    assert _to_ascii("hello") == "hello"


def test_poll_for_services_returns_first_item(mocked_service_info: ServiceInfo) -> None:
    services_catalogue.clear()
    services_catalogue.append(mocked_service_info)
    try:
        result = _poll_for_services()
        assert result == mocked_service_info
    finally:
        services_catalogue.clear()


def test_poll_for_services_timeout() -> None:
    services_catalogue.clear()
    with patch("powered.discovery.sleep"):
        result = _poll_for_services()
    assert result is None


def test_hwenergy_listener_add_service(mocked_service_info: ServiceInfo) -> None:
    services_catalogue.clear()
    try:
        listener = HWEnergyListener()
        zc_mock = MagicMock()
        zc_mock.get_service_info.return_value = mocked_service_info
        listener.add_service(zc_mock, "_hwenergy._tcp.local.", "p1meter-0a4066._hwenergy._tcp.local.")
        assert mocked_service_info in services_catalogue
    finally:
        services_catalogue.clear()
