# SPDX-License-Identifier: AGPL-3.0-only
# SPDX-FileCopyrightText: 2026 Univention GmbH

import logging

import pytest

from univention.provisioning.consumer.api import ProvisioningConsumerClient
from univention.provisioning.consumer.config import ProvisioningConsumerClientSettings
from univention.provisioning.models.message import RealmTopic

SECRET = "s3cr3t-subscription-password"


@pytest.mark.anyio
async def test_create_subscription_does_not_log_the_password(caplog, httpserver, monkeypatch):
    monkeypatch.setenv("PROVISIONING_API_BASE_URL", httpserver.url_for("").rstrip("/"))
    httpserver.expect_request("/v1/subscriptions", method="POST").respond_with_data("", status=201)

    with caplog.at_level(logging.DEBUG):
        async with ProvisioningConsumerClient(ProvisioningConsumerClientSettings()) as client:
            await client.create_subscription(
                name="foo",
                password=SECRET,
                realms_topics=[RealmTopic(realm="udm", topic="users/user")],
            )

    assert "foo" in caplog.text
    assert SECRET not in caplog.text
    assert SECRET in httpserver.log[0][0].get_data(as_text=True), "the password is still sent to the API"
