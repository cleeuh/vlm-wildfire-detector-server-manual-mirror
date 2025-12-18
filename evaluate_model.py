import numpy as np
import os

import torch
from PIL import Image
from io import BytesIO
from moondream import Moondream, detect_device
from queue import Queue
from threading import Thread
from transformers import (
    TextIteratorStreamer,
    CodeGenTokenizerFast as Tokenizer,
)
import re
import time

from fetch import *


def init_model():
    device, dtype = detect_device()
    if device != torch.device("cpu"):
        print("Using device:", device)
        print()

    # model_id = "vikhyatk/moondream1"
    model_id = "./model"
    tokenizer = Tokenizer.from_pretrained(model_id)
    moondream = Moondream.from_pretrained(model_id).to(device=device, dtype=dtype)
    moondream.eval()

    return moondream, tokenizer


def prompt(moondream, tokenizer, snapshot, prompt):
    image = Image.open(snapshot)
    # image = Image.fromarray(np.array(snapshot), 'RGB')
    image_embeds = moondream.encode_image(image)

    result_queue = Queue()

    thread_args = (image_embeds, prompt, tokenizer)
    thread_kwargs = {"result_queue": result_queue}

    thread = Thread(
        target=moondream.answer_question,
        args=thread_args,
        kwargs=thread_kwargs,
    )

    thread.start()
    thread.join()

    answer = result_queue.get()
    return answer


def get_data(directory):
    directory_imgs = os.path.join(directory, "images")
    directory_labels = os.path.join(directory, "labels")

    files = os.listdir(directory_imgs)
    f_names = [(f_name, f'{f_name.split(".")[0]}.txt') for f_name in files]
    # print(f_names)

    dataset = []

    for img_path, label_path in f_names:
        path = os.path.join(directory_labels, label_path)
        if os.path.isfile(path):
            with open(path, "r") as f:
                content = f.read()
                # 0: smoke, 1: fire
                if "1" in {line.split(" ")[0] for line in content.split("\n") if line.strip() != ""}:
                    dataset.append((os.path.join(directory_imgs, img_path), "fire"))
                elif "0" in {line.split(" ")[0] for line in content.split("\n") if line.strip() != ""}:
                    dataset.append((os.path.join(directory_imgs, img_path), "fire"))
                else:
                    dataset.append((os.path.join(directory_imgs, img_path), "non"))
        else:
            print(f"\nFile {file_to_read} does not exist in the directory.")

    X = []
    y = []
    [(X.append(_x), y.append(_y)) for _x, _y in dataset]

    return X, y


class Eval():
    def __init__(self):
        self.fn_out = []
        self.fp_out = []
        self.confusion_matrix = {"TP": 0, "FP": 0, "TN": 0, "FN": 0}

    def evaluate(self, predicted, actual, img=""):
        if actual == "yes":
            if predicted == actual:
                self.confusion_matrix["TP"] += 1
            elif predicted != actual:
                self.confusion_matrix["FN"] +=1
                self.fn_out.append(img)
                
        else:
            if predicted == actual:
                self.confusion_matrix["TN"] += 1
            elif predicted != actual:
                self.confusion_matrix["FP"] +=1
                self.fp_out.append(img)

    def results(self):
        return self.confusion_matrix

def main():
    mapping = {"yes": 1, "no": 0}
    moondream, tokenizer = init_model()
    evaluation = Eval()

    X, y = get_data("./test_data/test")
    for image, y in zip(X, y):
        # response = prompt(moondream, tokenizer, image, "Is there a fire (fire that can cause damage) in this image? YES OR NO ANSWER ONLY!") #{'TP': 1778, 'FP': 71, 'TN': 1934, 'FN': 523}
        # response = prompt(moondream, tokenizer, image, "Is there a fire (fire that can cause damage) or any indication of fire such as smoke in this image? YES OR NO ANSWER ONLY!")
        # response = prompt(moondream, tokenizer, image, "Is there a fire or any indicatiors of fire such as smoke in this image? YES OR NO ANSWER ONLY!") # {'TP': 1607, 'FP': 37, 'TN': 1968, 'FN': 694}
        response = prompt(moondream, tokenizer, image, "Is there a fire or any indicatiors of fire such as smoke in this image? Examine the subtleties carefully. YES OR NO ANSWER ONLY!")
        # Do ensemble of experts to get a confidence measure?
        # response = prompt(moondream, tokenizer, image, "Assume the role of a analyst.  Is there a fire (fire that can cause damage) in this image? YES OR NO ANSWER ONLY!")
        # response = prompt(moondream, tokenizer, image, "Assume the role of a scientist.  Is there a fire (fire that can cause damage) in this image? YES OR NO ANSWER ONLY!")
        response = response.lower()

        evaluation.evaluate(response, {"fire": "yes", "non": "no"}.get(y, "no"), img=image)

        time_ns = int(time.time_ns())
        print("correct" if response == {"fire": "yes", "non": "no"}.get(y, "no") else "incorrect", response, mapping.get(response, -1), y, "" if response == {"fire": "yes", "non": "no"}.get(y, "no") else image)

    print(evaluation.results())
    # time.sleep(60)
    # must evaluate grayscale
    # must evaluate raindrops on camera
    # must evaluate bloom

if __name__ == "__main__":
    main()
