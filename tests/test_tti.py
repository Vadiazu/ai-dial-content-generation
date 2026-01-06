import os
from pathlib import Path
from task.text_to_image import task_tti as tti_mod
from task._models.message import Message
from task._models.role import Role
from task._models.custom_content import CustomContent, Attachment


def test_generation_and_save(monkeypatch, tmp_path, capsys):
    # Provide test API key and mock client
    monkeypatch.setattr(tti_mod, "API_KEY", "testkey")

    class DummyClient:
        def __init__(self, endpoint, deployment_name, api_key):
            pass

        def get_completion(self, messages, **kwargs):
            # Return a fake attachment with base64 PNG
            b64 = (
                "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwC"
                "AAAAC0lEQVR4nGMAAQAABQABDQottAAAAABJRU5ErkJggg=="
            )
            att = Attachment(title="test.png", data=b64, type="image/png")
            return Message(role=Role.SYSTEM, content="", custom_content=CustomContent(attachments=[att]))

    monkeypatch.setattr(tti_mod, "DialModelClient", DummyClient)

    # Ensure outputs dir is unique for test run
    project_outputs = Path(__file__).parent.parent / "outputs"
    if project_outputs.exists():
        for f in project_outputs.iterdir():
            if f.is_file():
                f.unlink()

    tti_mod.start()

    captured = capsys.readouterr()
    assert "Received" in captured.out or "No attachments found" in captured.out

    # Check that at least one file exists in outputs
    files = list(project_outputs.glob("tti_*.png"))
    assert len(files) >= 1

    # Cleanup
    for f in files:
        f.unlink()
