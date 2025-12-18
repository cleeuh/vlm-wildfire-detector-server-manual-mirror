import json
import os
from sklearn.metrics import confusion_matrix
import numpy as np
import matplotlib.pyplot as plt
from sklearn.datasets import make_classification
from sklearn.metrics import confusion_matrix, ConfusionMatrixDisplay
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from sklearn.model_selection import train_test_split
from sklearn.svm import SVC

def main():
    actual_labels = []
    predicted_labels = []
    mmap = {"yes": 0, "no": 1}

    with open('moondream_output.json', 'r') as json_file:
        loaded_list = json.load(json_file)
        predicted_labels = loaded_list[0]
        actual_labels = loaded_list[1]

    

    actual_labels = [mmap[n] for n in actual_labels]
    predicted_labels = [mmap[n] for n in predicted_labels]

    cm = confusion_matrix(actual_labels, predicted_labels)

    # Display confusion matrix
    print("Confusion Matrix:")
    print(cm)


    disp = ConfusionMatrixDisplay(confusion_matrix=cm,
                                 display_labels=["Fire", "No Fire"])
    disp.plot()
    disp = disp.plot(cmap=plt.cm.Reds,values_format='g')
    plt.savefig('cm.png')
    plt.show()

    # Calculate metrics
    accuracy = accuracy_score(actual_labels, predicted_labels)
    precision = precision_score(actual_labels, predicted_labels, average='binary', pos_label=0)
    recall = recall_score(actual_labels, predicted_labels, average='binary', pos_label=0)
    f1 = f1_score(actual_labels, predicted_labels, average='binary', pos_label=0)

    print(f"{'accuracy':<15}", accuracy)
    print(f"{'precision':<15}", precision)
    print(f"{'recall':<15}", recall)
    print(f"{'f1':<15}", f1)


if __name__ == "__main__":
    main()