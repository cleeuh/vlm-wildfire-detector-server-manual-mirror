import os
import time
import sqlite3

from discord_webhook import DiscordWebhook, DiscordEmbed

from io import BytesIO

from fetch import *
from email_service import *
from models import *
from prompts import Prompts

from datetime import datetime, timedelta

def background_auto_inference():
    conn = sqlite3.connect('../data/vlm.db')
    cursor = conn.cursor()

    model_provider = Models()
    models = {
        # "moondream": model_provider.moondream,
        "gpt-4o-mini-azure": model_provider.azure4omini,
        "gpt-4.1-nano-azure": model_provider.azure41nano,
#        "gpt-4-turbo-2024-04-09": openai4,
        # "gpt-4o": model_provider.openai4o,
    }
    
    mapping = {"yes": 1, "no": 0}
    alert_keywords = ["yes"]
    username = os.environ.get('SAGE_USER', "")
    password = os.environ.get('SAGE_PASS', "")
    discord_webhook_url_w069 = os.environ.get('DISCORD_WEBHOOK_URL_W069', "")
    discord_webhook_url_w097 = os.environ.get('DISCORD_WEBHOOK_URL_W097', "")
    discord_webhook_url_w069_alert = os.environ.get('DISCORD_WEBHOOK_URL_W069_ALERT', "")
    discord_webhook_url_w097_alert = os.environ.get('DISCORD_WEBHOOK_URL_W097_ALERT', "")
    # Legacy
    discord_webhook_url = os.environ.get('DISCORD_WEBHOOK_URL', "")
    discord_webhook_url_alert = os.environ.get('DISCORD_WEBHOOK_URL_ALERT', "")
    # Email
    email_user = os.environ.get('EMAIL_USER', "")
    email_pass = os.environ.get('EMAIL_PASS', "")
    email_target = os.environ.get('EMAIL_SEND_TO', "")

    while True:
        try:
            inference_requests = Prompts().inference_requests

            for job in inference_requests:
                urls = job["urls"]
                prompts = job["prompts"]
                for url in urls:
                    image = fetch_waggle_image(url, username, password)
                    if image != None:
                        responses = {}
                        for prompt in prompts:
                            for llm, func in models.items():
                                try:
                                    cursor.execute("SELECT COUNT(*) FROM vlm WHERE image = ? AND prompt = ? AND model = ?", (url, prompt, llm))
                                    count = cursor.fetchone()[0]

                                    if count <= 0:

                                        response = func(image, prompt)

                                        result = cursor.execute('''
                                            INSERT INTO vlm (model, prompt, image, response, output) 
                                            VALUES (?, ?, ?, ?, ?) 
                                            RETURNING id, timestamp
                                        ''', (llm, prompt, url, response, mapping.get(response.lower(), -1)))

                                        row = result.fetchone()
                                        id, timestamp = row
                                        timestamp = datetime.strptime(timestamp.split('+')[0], "%Y-%m-%d %H:%M:%S")

                                        hawaii_timestamp = timestamp - timedelta(hours=10)

                                        conn.commit()

                                        if llm not in responses:
                                            responses[llm] = []
                                        string_time = hawaii_timestamp.strftime("%Y-%m-%d %H:%M:%S") + 'HST'
                                        responses[llm].append((prompt, response, string_time))
                                    else:
                                        print("skipping")
                                except Exception as e:
                                    print(e)

                        if len(responses.keys()) != 0:
                            entry = "\n\n".join(['**' + model + '**\n- ' + '\n- '.join(['**[' + output[2] + ']** ' + output[0] + ": \n  - " + output[1] for output in outputs]) for model, outputs in responses.items()])
                            print("Alerts", [any(keyword.lower() in output[1].lower() for keyword in alert_keywords) for model, outputs in responses.items() for output in outputs])
                            alert = any([any(keyword.lower() in output[1].lower() for keyword in alert_keywords) for model, outputs in responses.items() for output in outputs])

                            if (job["discord-webhook"]["all"] != ""):
                                # formated_post = f"""{'@everyone' if alert else ''}\n{entry}"""
                                formated_post = f"""\n{entry}"""[:4096]
                                webhook = DiscordWebhook(url=job["discord-webhook"]["all"])
                                embed = DiscordEmbed(title=f'[{job["node"]}] Check-in:', description=formated_post)
                                webhook.add_file(file=BytesIO(image).getvalue(), filename='image.jpg')
                                webhook.add_embed(embed)

                                webhook_response = webhook.execute()
                    
                            if (job["discord-webhook"]["alert"] != "" and alert):
                                formated_post = f"""\n{entry}"""[:4096]
                                webhook = DiscordWebhook(url=job["discord-webhook"]["alert"])
                                embed = DiscordEmbed(title=f'[{job["node"]}] Check-in:', description=formated_post)
                                webhook.add_file(file=BytesIO(image).getvalue(), filename='image.jpg')
                                webhook.add_embed(embed)

                                webhook_response = webhook.execute()

                            if (email_user != "" and email_pass != "" and alert):
                                sender_email = email_user
                                sender_password = email_pass
                                receiver_email = email_target
                                subject = f"[SAGE_NODE] ALERT"
                                message = f"{url}\n\n[{job['node']}]\n\n{entry}"

                                send_email(sender_email, sender_password, receiver_email, subject, message, image=BytesIO(image))
                        else:
                            print("no updates needed")
        except Exception as e:
            print(e)

        time.sleep(60 * 30)

if __name__ == "__main__":
    background_auto_inference()
