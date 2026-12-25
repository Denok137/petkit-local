"""An HTTP heartbeat must announce the offline -> online transition."""

from aiohttp.test_utils import TestClient, TestServer

from petkit_local.devices.registry import DeviceRegistry
from petkit_local.http.server import create_app

HDR = {"X-Device": "id=100&sn=SN100"}
CONFIG = {"api_url": "http://server/6/", "mqtt_port": 1883, "proxy_mode": False}


async def test_heartbeat_announces_online_once_on_transition():
    reg = DeviceRegistry()
    app = create_app(reg, CONFIG)
    calls = []

    async def seen(device):
        calls.append((device.petkit_id, device.online))

    app["on_device_seen"] = seen
    client = TestClient(TestServer(app))
    await client.start_server()
    try:
        r = await client.post("/6/t5/dev_signup", headers=HDR)
        assert r.status == 200
        dev = reg.get(100)
        assert dev is not None
        # A persisted device loads offline until its first contact after the
        # restart. Signup is not part of that path, so reset the flag here.
        dev.online = False
        calls.clear()

        r = await client.get("/6/poll/t5/heartbeat", headers=HDR)
        assert r.status == 200
        assert dev.online is True
        assert calls == [(100, True)]

        # Staying online is not another transition and must not spam HA.
        r = await client.get("/6/poll/t5/heartbeat", headers=HDR)
        assert r.status == 200
        assert calls == [(100, True)]
    finally:
        await client.close()
