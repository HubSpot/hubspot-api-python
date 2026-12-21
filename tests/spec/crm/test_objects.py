from types import SimpleNamespace
from unittest.mock import Mock, call

from hubspot import HubSpot
from hubspot.crm.objects import BasicApi, BatchApi, SearchApi


def test_is_discoverable():
    apis = HubSpot().crm.objects
    assert isinstance(apis.basic_api, BasicApi)
    assert isinstance(apis.batch_api, BatchApi)
    assert isinstance(apis.search_api, SearchApi)


def test_get_all_applies_a_total_limit_across_custom_object_pages(monkeypatch):
    first_page = SimpleNamespace(
        results=["first"], paging=SimpleNamespace(next=SimpleNamespace(after="page-2"))
    )
    second_page = SimpleNamespace(results=["second"], paging=None)
    get_page = Mock(side_effect=[first_page, second_page])
    monkeypatch.setattr(BasicApi, "get_page", get_page)

    results = HubSpot().crm.objects.get_all(
        "2-123", limit=2, properties_with_history=["reference"]
    )

    assert results == ["first", "second"]
    assert get_page.call_args_list == [
        call(
            object_type="2-123",
            after=None,
            limit=2,
            properties_with_history=["reference"],
        ),
        call(
            object_type="2-123",
            after="page-2",
            limit=1,
            properties_with_history=["reference"],
        ),
    ]
