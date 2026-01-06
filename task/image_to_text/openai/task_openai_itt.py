import base64
from pathlib import Path

from task._utils.constants import API_KEY, DIAL_CHAT_COMPLETIONS_ENDPOINT
from task._utils.model_client import DialModelClient
from task._models.role import Role
from task.image_to_text.openai.message import ContentedMessage, TxtContent, ImgContent, ImgUrl


def start() -> None:
    project_root = Path(__file__).parent.parent.parent.parent
    image_path = project_root / "dialx-banner.png"

    with open(image_path, "rb") as image_file:
        image_bytes = image_file.read()
    base64_image = base64.b64encode(image_bytes).decode('utf-8')

    # Build the model client
    deployment = "gpt-4o"  # Default deployment name; change as needed
    client = DialModelClient(endpoint=DIAL_CHAT_COMPLETIONS_ENDPOINT, deployment_name=deployment, api_key=API_KEY)

    # Compose messages: embed image as data URL and ask for a description
    # Compose base64 data URL
    ext = image_path.suffix.lstrip('.') or 'png'
    data_url = f"data:image/{ext};base64,{base64_image}"

    img_content = ImgContent(image_url=ImgUrl(url=data_url))
    txt_content = TxtContent(text="Please describe what you see in this image.")

    user_message = ContentedMessage(role=Role.USER, content=[img_content, txt_content])

    try:
        print("Sending request to model (base64-embedded image)...")
        response = client.get_completion(messages=[user_message])

        print("Model response content:")
        print(response.content)

        if response.custom_content and response.custom_content.attachments:
            print("Attachments returned by model:")
            for att in response.custom_content.attachments:
                print(att)

    except Exception as e:
        print(f"Error while calling model: {e}")


if __name__ == "__main__":
    start()