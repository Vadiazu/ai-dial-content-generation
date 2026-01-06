from task.image_to_text.openai import task_openai_itt as openai_mod
from task._models.message import Message
from task._models.role import Role


class DummyClient:
    def __init__(self, endpoint, deployment_name, api_key):
        self.endpoint = endpoint
        self.deployment_name = deployment_name
        self.api_key = api_key

    def get_completion(self, messages, **kwargs):
        # Verify message structure: the first message should be ContentedMessage with content list
        assert isinstance(messages, list)
        msg = messages[0]
        d = msg.to_dict()
        assert d["role"] == Role.USER.value
        contents = d["content"]
        # Expect image and text
        assert any(c.get("type") == "image_url" for c in contents)
        assert any(c.get("type") == "text" for c in contents)
        return Message(role=Role.SYSTEM, content="ok")


def test_start_prints_model_response(monkeypatch, capsys):
    monkeypatch.setattr(openai_mod, "API_KEY", "testkey")
    monkeypatch.setattr(openai_mod, "DialModelClient", DummyClient)

    openai_mod.start()

    captured = capsys.readouterr()
    assert "Model response content:" in captured.out
    assert "ok" in captured.out
