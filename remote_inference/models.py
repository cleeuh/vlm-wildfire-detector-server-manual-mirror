import os

import base64
import requests

import moondreamzz as md
from PIL import Image
import io

class API:
    @staticmethod
    def azureBase(image, prompt, model):
        # OpenAI API Key
        api_key = os.environ.get('AZURE_API_KEY', "")

        base64_image = base64.b64encode(image).decode('utf-8')

        headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
        }

        payload = {
        "model": model,
        "messages": [
            {
            "role": "user",
            "content": [
                {
                "type": "text",
                "text": prompt
                },
                {
                "type": "image_url",
                "image_url": {
                    "url": f"data:image/jpeg;base64,{base64_image}",
                    "detail": "high"
                }
                }
            ]
            }
        ],
        "max_tokens": 300
        }

        response = requests.post(f"https://dev-sage3-us2.openai.azure.com/openai/deployments/{model}/chat/completions?api-version=2024-12-01-preview", headers=headers, json=payload)

        # print(response.json())
        try:
        #   print(response.json())
            return response.json()["choices"][0]["message"]["content"]
        except:
            return "ERROR"
        # return response

    @staticmethod
    def openaiBase(image, prompt, model):
        # OpenAI API Key
        api_key = os.environ.get('OPENAI_API_KEY', "")

        base64_image = base64.b64encode(image).decode('utf-8')

        headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
        }

        payload = {
        "model": model,
        "messages": [
            {
            "role": "user",
            "content": [
                {
                "type": "text",
                "text": prompt
                },
                {
                "type": "image_url",
                "image_url": {
                    "url": f"data:image/jpeg;base64,{base64_image}",
                    "detail": "high"
                }
                }
            ]
            }
        ],
        "max_tokens": 300
        }

        response = requests.post("https://api.openai.com/v1/chat/completions", headers=headers, json=payload)

        # print(response.json())
        try:
            return response.json()["choices"][0]["message"]["content"]
        except:
            return "ERROR"
        # return response


class Models:
    def __init__(self):
        self.moondream_model = None

    def moondream(self, image, prompt):
        if not self.moondream_model:
            self.moondream_model = md.vl(model="./models/moondream-2b-int8.mf")

        image = Image.open(io.BytesIO(image))
        encoded_image = self.moondream_model.encode_image(image)
        answer = self.moondream_model.query(encoded_image, prompt)["answer"]

        return answer

    def azure4omini(self, image, prompt):
        return API.azureBase(image, prompt, "gpt-4o-mini")

    def azure41nano(self, image, prompt):
        return API.azureBase(image, prompt, "gpt-4.1-nano")

    def openai4omini(self, image, prompt):
        return API.openaiBase(image, prompt, "gpt-4o-mini")

    def openai4(self, image, prompt):
        return API.openaiBase(image, prompt, "gpt-4-turbo-2024-04-09")

    def openai4o(self, image, prompt):
        return API.openaiBase(image, prompt, "gpt-4o")
