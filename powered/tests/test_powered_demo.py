from zeroconf import ServiceInfo
from powered.demo import demo_poll_for_services, demo_http_handler


def test_demo_poll_for_services() -> None:
    service = demo_poll_for_services()
    assert isinstance(service, ServiceInfo)
    assert service.port == 80


def test_demo_http_handler() -> None:
    result = demo_http_handler("http://192.168.86.249:80/api/v1/data")
    assert "active_power_w" in result
    assert "total_power_import_kwh" in result
    assert "total_power_export_kwh" in result
    assert -3000 <= result["active_power_w"] < 3000
