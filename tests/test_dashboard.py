from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from streamlit.testing.v1 import AppTest
from backend.main import app, MODEL


@pytest.mark.skipif(not MODEL.exists(), reason="Train first")
def test_views():
    client = TestClient(app)
    with (
        patch("requests.get", side_effect=client.get),
        patch("requests.post", side_effect=client.post),
    ):
        ui = AppTest.from_file("frontend/app.py", default_timeout=30).run()
        ui.button[0].click().run()
        assert not ui.exception and ui.metric
        for view in ("Operations", "Model comparison", "Festival simulator"):
            ui.radio[0].set_value(view).run()
            assert not ui.exception and not ui.error
        ui.checkbox[0].check().run()
        ui.checkbox[1].check().run()
        assert not ui.exception and ui.metric
