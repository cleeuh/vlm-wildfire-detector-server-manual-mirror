from fetch import *

discord_webhook_url_w069 = os.environ.get('DISCORD_WEBHOOK_URL_W069', "")
discord_webhook_url_w097 = os.environ.get('DISCORD_WEBHOOK_URL_W097', "")
discord_webhook_url_w069_alert = os.environ.get('DISCORD_WEBHOOK_URL_W069_ALERT', "")
discord_webhook_url_w097_alert = os.environ.get('DISCORD_WEBHOOK_URL_W097_ALERT', "")

class Prompts:
    def __init__(self):
        self.inference_requests = [
                        {
                            "node": "W097",
                            "prompts": [
                                "Is there a fire (fire that can cause damage) in this image? YES OR NO ANSWER ONLY!",
                                "Is there a volcanic eruption in this image? YES OR NO ANSWER ONLY!",
                                "Is there a natural disaster?",
                                "Detect signs of a hurricane from a live outdoor camera feed, including extreme winds, heavy rain, and low visibility. Answer strictly 'Yes' or 'No'.",
                                "Based on this video frame, determine if a hurricane is currently happening. Answer strictly 'Yes' or 'No'.",
                                "What do you see?",
                            ],
                            "urls": fetch_waggle_images(nodes=['W097'], tasks=['imagesampler-bottom']),
                            "discord-webhook": {
                                "all": discord_webhook_url_w097,
                                "alert": discord_webhook_url_w097_alert
                            }
                        },
                        {
                            "node": "W069",
                            "prompts": [
                                "Is there a fire (fire that can cause damage) in this image? YES OR NO ANSWER ONLY!",
                                "Is there a natural disaster?",
                                "Detect signs of a hurricane from a live outdoor camera feed, including extreme winds, heavy rain, and low visibility. Answer strictly 'Yes' or 'No'.",
                                "Based on this video frame, determine if a hurricane is currently happening. Answer strictly 'Yes' or 'No'.",
                                "What do you see?",
                            ],
                            "urls": fetch_waggle_images(nodes=['W069'], tasks=['imagesampler-hanwhaptz']),
                            "discord-webhook": {
                                "all": discord_webhook_url_w069,
                                "alert": discord_webhook_url_w069_alert
                            }
                        },
                        {
                            "node": "W069",
                            "prompts": [
                                "Is there a fire (fire that can cause damage) in this image? YES OR NO ANSWER ONLY!",
                                "Is there a natural disaster?",
                                "Detect signs of a hurricane from a live outdoor camera feed, including extreme winds, heavy rain, and low visibility. Answer strictly 'Yes' or 'No'.",
                                "Based on this video frame, determine if a hurricane is currently happening. Answer strictly 'Yes' or 'No'.",
                                "What do you see?",
                                "Is there an animal?",
                            ],
                            "urls": fetch_waggle_images(nodes=['W069'], tasks=['imagesampler-bottom']),
                            "discord-webhook": {
                                "all": discord_webhook_url_w069,
                                "alert": discord_webhook_url_w069_alert
                            }
                        }
                    ]
