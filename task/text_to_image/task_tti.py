import asyncio
from datetime import datetime

from task._models.custom_content import Attachment
from task._utils.constants import API_KEY, DIAL_URL, DIAL_CHAT_COMPLETIONS_ENDPOINT
from task._utils.bucket_client import DialBucketClient
from task._utils.model_client import DialModelClient
from task._models.message import Message
from task._models.role import Role

class Size:
    """
    The size of the generated image.
    """
    square: str = '1024x1024'
    height_rectangle: str = '1024x1792'
    width_rectangle: str = '1792x1024'


class Style:
    """
    The style of the generated image. Must be one of vivid or natural.
     - Vivid causes the model to lean towards generating hyper-real and dramatic images.
     - Natural causes the model to produce more natural, less hyper-real looking images.
    """
    natural: str = "natural"
    vivid: str = "vivid"


class Quality:
    """
    The quality of the image that will be generated.
     - ‘hd’ creates images with finer details and greater consistency across the image.
    """
    standard: str = "standard"
    hd: str = "hd"

async def _save_images(attachments: list[Attachment]):
    from pathlib import Path
    import base64
    import httpx

    out_dir = Path(__file__).parent.parent.parent / "outputs"
    out_dir.mkdir(parents=True, exist_ok=True)

    async with DialBucketClient(api_key=API_KEY, base_url=DIAL_URL) as bucket:
        for idx, att in enumerate(attachments, start=1):
            data_bytes: bytes | None = None
            ext = "png"

            # If attachment contains inline base64 data
            if att.data:
                data = att.data
                if data.startswith("data:"):
                    # data URL format: data:<mime>;base64,<data>
                    header, b64 = data.split(',', 1)
                    mime = header.split(':')[1].split(';')[0]
                    ext = mime.split('/')[-1]
                    data_bytes = base64.b64decode(b64)
                else:
                    # raw base64
                    data_bytes = base64.b64decode(data)

            # Otherwise, fetch by URL
            elif att.url:
                url = att.url
                # If it's an absolute HTTP URL
                if url.startswith('http'):
                    async with httpx.AsyncClient() as client:
                        r = await client.get(url)
                        r.raise_for_status()
                        data_bytes = r.content
                else:
                    # Normalize URL for bucket client if it begins with /v1/
                    normalized = url[4:] if url.startswith('/v1/') else url
                    data_bytes = await bucket.get_file(normalized)

                # Try to infer extension from type or url
                if att.type:
                    ext = att.type.split('/')[-1]
                else:
                    try:
                        from urllib.parse import urlparse
                        parsed = urlparse(url)
                        path = Path(parsed.path)
                        if path.suffix:
                            ext = path.suffix.lstrip('.')
                    except Exception:
                        pass

            if not data_bytes:
                print(f"Could not obtain bytes for attachment: {att}")
                continue

            timestamp = datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')
            filename = out_dir / f"tti_{timestamp}_{idx}.{ext}"
            with open(filename, 'wb') as f:
                f.write(data_bytes)

            print(f"Saved generated image to: {filename}")


def start() -> None:
    deployment = "imagegeneration@005"

    try:
        client = DialModelClient(endpoint=DIAL_CHAT_COMPLETIONS_ENDPOINT, deployment_name=deployment, api_key=API_KEY)

        prompt = "Sunny day on Bali, beach, palm trees, bright sunlight"
        msg = Message(role=Role.USER, content=f"Generate an image: {prompt}")

        custom_fields = {
            "prompt": prompt,
            "size": Size.square,
            "style": Style.natural,
            "quality": Quality.hd,
        }

        print("Requesting image generation with custom fields...")
        try:
            response = client.get_completion(messages=[msg], custom_fields=custom_fields)
        except Exception as e:
            err = str(e)
            print(f"Generation request failed: {err}")
            # Fallback: try a minimal request without custom_fields if the server complains about extra inputs
            if "Extra inputs are not permitted" in err or "validation errors" in err:
                print("Retrying with a minimal prompt-only request (no custom_fields)...")
                response = client.get_completion(messages=[msg])
            else:
                raise

        if response.custom_content and response.custom_content.attachments:
            attachments = response.custom_content.attachments
            print(f"Received {len(attachments)} attachments from generation; saving...")
            asyncio.run(_save_images(attachments))
        else:
            print("No attachments found in response.")

    except Exception as e:
        print(f"Error while generating or saving images: {e}")


if __name__ == "__main__":
    start()
