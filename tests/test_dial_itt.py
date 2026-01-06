from task.image_to_text import task_dial_itt as dial_mod
from task._models.message import Message
from task._models.role import Role
from task._models.custom_content import CustomContent, Attachment


class DummyBucket:
    def __init__(self, api_key, base_url):
        self.api_key = api_key
        self.base_url = base_url

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        return False

    async def put_file(self, name, mime_type, content):
        return {"url": f"/v1/files/appdata/{name}", "path": "appdata", "name": name}

    async def get_file(self, url):
        return b"fake-image-bytes"


class DummyClient:
    def __init__(self, endpoint, deployment_name, api_key):
        self.endpoint = endpoint
        self.deployment_name = deployment_name
        self.api_key = api_key

    def get_completion(self, messages, **kwargs):
        return Message(role=Role.SYSTEM, content="I see an image")


def test_upload_and_model_call(monkeypatch, capsys):
    monkeypatch.setattr(dial_mod, "API_KEY", "testkey")
    monkeypatch.setattr(dial_mod, "DialBucketClient", DummyBucket)
    monkeypatch.setattr(dial_mod, "DialModelClient", DummyClient)

    dial_mod.start()

    captured = capsys.readouterr()
    assert "Uploaded attachment:" in captured.out
    assert "Model response:" in captured.out
    assert "I see an image" in captured.out
