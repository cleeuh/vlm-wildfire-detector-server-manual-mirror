import sage_data_client
import requests
from requests.auth import HTTPBasicAuth
import os

def fetch_waggle_images(nodes=['W097', 'W069'], tasks=['imagesampler-bottom']):
    all_urls = []

    for node in nodes:
        for task in tasks:
            try:
                df = sage_data_client.query(
                    start="-12h", 
                    filter={
                        "vsn": node,
                        "task": task
                    }
                )

                url  = [df[(df['name'] == "upload")].iloc[-1]['value']]
                all_urls = all_urls + url
            except:
                pass
    return all_urls


def fetch_waggle_image(url, username, password):
    try:
        print(url)

        auth = HTTPBasicAuth(username, password)
        response = requests.get(url, auth=auth)
        if response.status_code == 200:
            content_type = 'image'
            file_extension = os.path.splitext(url)[1].lower()

            if 'image' in content_type or file_extension in {'.jpg', '.jpeg', '.png', '.gif'}:
                return response.content
            else:
                print("The URL does not contain a valid image.")
        else:
            print(f"Failed to fetch the image. Status code: {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"An error occurred: {e}")
    
    return None


