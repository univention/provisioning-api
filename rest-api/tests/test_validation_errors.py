# SPDX-License-Identifier: AGPL-3.0-only
# SPDX-FileCopyrightText: 2026 Univention GmbH

import pytest
from fastapi.testclient import TestClient

from univention.provisioning.rest.config import app_settings
from univention.provisioning.rest.dependencies import _kv_dependency, _mq_dependency
from univention.provisioning.rest.main import app

SECRET = "s3cr3t-subscription-password"
INVALID_BOOL = "not-a-bool"


@pytest.fixture
def client():
    # Without the context manager, TestClient does not run the startup hook that connects to NATS.
    app.dependency_overrides[_kv_dependency] = lambda: None
    app.dependency_overrides[_mq_dependency] = lambda: None
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def rejected(caplog, client):
    settings = app_settings()
    response = client.post(
        "/v1/subscriptions",
        auth=(settings.admin_username, settings.admin_password),
        # realms_topics is missing and request_prefill is not a boolean
        json={"name": "foo", "password": SECRET, "request_prefill": INVALID_BOOL},
    )
    assert response.status_code == 422
    return {"log": caplog.text, "response": response.text}


@pytest.mark.parametrize("output", ["log", "response"])
def test_422_names_each_error_without_the_submitted_values(rejected, output):
    text = rejected[output]
    assert SECRET not in text
    assert INVALID_BOOL not in text
    assert "'loc': ('body', 'realms_topics')" in text
    assert "'type': 'missing'" in text
    assert "'loc': ('body', 'request_prefill')" in text
    assert "'type': 'bool_parsing'" in text
