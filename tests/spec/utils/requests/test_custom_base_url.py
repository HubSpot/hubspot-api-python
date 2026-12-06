import pytest

from hubspot.utils.requests.http_request_builder import Request


@pytest.mark.parametrize(
    "base_url, path",
    [
        ("https://example.test/gateway/", "/crm/v3/objects/contacts"),
        ("https://example.test/gateway", "crm/v3/objects/contacts"),
    ],
)
def test_generate_url_joins_base_path_and_endpoint(base_url, path):
    request = Request({"base_url": base_url}, {"path": path, "qs": {"limit": 5}})
    assert request.get_url() == "https://example.test/gateway/crm/v3/objects/contacts?limit=5"
