from aiohttp import web
from aiohttp.test_utils import make_mocked_request

from petkit_local.web.api.sounds import _sounds_dir, sound_list_for_device


def test_device_facing_app_uses_config_not_panel_cfg(tmp_path):
    app = web.Application()
    app["config"] = {"data_dir": str(tmp_path)}
    request = make_mocked_request("GET", "/", app=app)
    assert _sounds_dir(request, 300018350) == str(tmp_path / "sounds" / "300018350")
    assert sound_list_for_device(request, 300018350, "https://example.test:9000") == []


def test_panel_app_still_uses_cfg(tmp_path):
    app = web.Application()
    app["cfg"] = {"data_dir": str(tmp_path / "panel")}
    app["config"] = {"data_dir": str(tmp_path / "device")}
    request = make_mocked_request("GET", "/", app=app)
    assert _sounds_dir(request, 7) == str(tmp_path / "panel" / "sounds" / "7")
