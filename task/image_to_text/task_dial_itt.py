import asyncio
from io import BytesIO
from pathlib import Path

from task._models.custom_content import Attachment, CustomContent
from task._utils.constants import API_KEY, DIAL_URL, DIAL_CHAT_COMPLETIONS_ENDPOINT
from task._utils.bucket_client import DialBucketClient
from task._utils.model_client import DialModelClient
from task._models.message import Message
from task._models.role import Role


async def _put_image() -> Attachment:
    file_name = 'dialx-banner.png'
    image_path = Path(__file__).parent.parent.parent / file_name
    mime_type_png = 'image/png'

    async with DialBucketClient(api_key=API_KEY, base_url=DIAL_URL) as bucket:
        with open(image_path, 'rb') as f:
            data = BytesIO(f.read())
            data.seek(0)

        file_info = await bucket.put_file(name=file_name, mime_type=mime_type_png, content=data)

    # Determine accessible URL or path from file_info
    url = None
    # Common keys to look for
    for key in ("url", "path", "file", "key", "name"):
        if isinstance(file_info, dict) and file_info.get(key):
            url = file_info.get(key)
            break

    if not url:
        # Fallback to constructing path-like reference
        url = f"/v1/files/{file_info.get('path','')}/{file_name}" if isinstance(file_info, dict) else file_name

    return Attachment(title=file_name, url=url, type=mime_type_png)


def start() -> None:
    deployment = "gpt-4o"
    try:
        attachment = asyncio.run(_put_image())
        print("Uploaded attachment:", attachment)

        client = DialModelClient(endpoint=DIAL_CHAT_COMPLETIONS_ENDPOINT, deployment_name=deployment, api_key=API_KEY)

        msg = Message(
            role=Role.USER,
            content="What do you see on this picture?",
            custom_content=CustomContent(attachments=[attachment])
        )

        print("Sending request to model with bucket-hosted attachment...")
        response = client.get_completion(messages=[msg])

        print("Model response:")
        print(response.content)
        if response.custom_content and response.custom_content.attachments:
            print("Attachments returned by model:")
            for att in response.custom_content.attachments:
                print(att)

    except Exception as e:
        print(f"Error while uploading or calling model: {e}")


if __name__ == "__main__":
    start()
