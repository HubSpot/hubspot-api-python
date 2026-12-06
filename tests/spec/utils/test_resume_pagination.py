from types import SimpleNamespace
from unittest.mock import Mock, PropertyMock, patch

import pytest

from hubspot import HubSpot


@pytest.mark.parametrize("generic", [False, True])
def test_get_all_starts_at_supplied_cursor(generic):
    crm = HubSpot().crm
    discovery = crm.objects if generic else crm.contacts
    args = ("contacts",) if generic else ()
    page_client = Mock()
    page_client.get_page.side_effect = [
        SimpleNamespace(
            results=[1], paging=SimpleNamespace(next=SimpleNamespace(after="next"))
        ),
        SimpleNamespace(results=[2], paging=None),
    ]

    with patch.object(type(discovery), "basic_api", new_callable=PropertyMock) as api:
        api.return_value = page_client
        assert discovery.get_all(*args, after="resume") == [1, 2]

    assert [call.kwargs["after"] for call in page_client.get_page.call_args_list] == [
        "resume",
        "next",
    ]
