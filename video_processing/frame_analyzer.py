
import os
import base64
import json

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")
model_name = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

if not api_key:
    raise ValueError("GOOGLE_API_KEY is missing in .env")

llm = ChatGoogleGenerativeAI(
    model=model_name,
    google_api_key=api_key
)



def analyze_frame(image_path: str, timestamp_seconds: float) -> dict:
    """
    Analyse one extracted video frame and return structured JSON data.
    """

    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Image not found: {image_path}")

    with open(image_path, "rb") as image_file:
        image_data = base64.b64encode(
            image_file.read()
        ).decode("utf-8")

    message = HumanMessage(
        content=[
            {
                "type": "text",
                "text": f"""
You are analysing a frame from a security monitoring video.

Video timestamp: {timestamp_seconds} seconds.

Analyse the image and return ONLY valid JSON.
Do not include Markdown or explanations outside the JSON.

Use exactly this structure:

{{
    "timestamp_seconds": {timestamp_seconds},
    "objects": ["Person", "Car"],
    "people_count": 1,
    "vehicles": ["Sedan"],
    "animals": [],
    "activities": ["Person walking"],
    "scene_description": "A concise description of the scene.",
    "uncertainties": ["Distant objects are unclear."]
}}

Rules:
1. Include only objects actually visible.
2. Do not invent vehicle types or activities.
3. people_count must be an integer or null if it cannot be determined.
4. Use empty arrays when no objects are visible in a category.
5. Describe only what this individual frame shows.
6. Do not infer identity, criminal intent, or continuous movement.
7. Mention visibility limitations in uncertainties.
"""
            },
            {
                "type": "image_url",
                "image_url": {
                    "url": f"data:image/jpeg;base64,{image_data}"
                }
            }
        ]
    )

    response = llm.invoke([message])

    content = response.content

    if isinstance(content, list):
        content = "\n".join(
            block["text"]
            for block in content
            if isinstance(block, dict) and block.get("type") == "text"
        )

    # Remove Markdown code fences if the model adds them
    content = content.strip()

    if content.startswith("```"):
        content = content.split("\n", 1)[1]
        content = content.rsplit("```", 1)[0].strip()

    # Convert JSON text into a Python dictionary
    try:
        observation = json.loads(content)
    except json.JSONDecodeError as error:
        raise ValueError(
            f"Gemini returned invalid JSON: {content}"
        ) from error

    return observation
