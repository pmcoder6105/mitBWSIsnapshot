import torch, timm, PIL, os, sklearn, gc
import sklearn.preprocessing
import sklearn.model_selection
from timm.scheduler import CosineLRScheduler
from tqdm import tqdm
import cv2
import pandas as pd
import numpy as np
from PIL import Image
import torchvision.transforms as transforms
import matplotlib.pyplot as plt


import torch.nn as nn
import torch.nn.functional as F

import sys
import os

# Add the project root directory to the Python path.
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, project_root)

from models.DefaultCNN import DefaultCNN # This remains the same as you'll reuse the architecture
from endpoints.data_parser import datarow_to_state
from gameplay.enums import State
from gameplay.humanoid import Humanoid # Needed for get_all_states


# Define transforms (these can be shared or customized per dataset)
train_transform = transforms.Compose([
    transforms.Resize((512, 512)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
])
val_transform = transforms.Compose([
    transforms.Resize((512, 512)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
])

class Dataset(torch.utils.data.Dataset):
    def __init__(self, df, transforms, base_dir):
        self.df = df
        self.base_dir = base_dir
        self.transforms = transforms

    def __len__(self):
        return len(self.df)

    def __getitem__(self, i):
        row = self.df.iloc[i]
        img_filename = row['Filename']
        target = row['state']
        image_full_path = os.path.join(self.base_dir, img_filename)

        try:
            image = Image.open(image_full_path).convert('RGB')
        except FileNotFoundError:
            print(f"Error: Image not found at {image_full_path}")
            raise

        image = self.transforms(image)
        return image, torch.tensor(target).long()

# Define the root path for your data folder
DATA_ROOT = '/Users/suvansharma/Downloads/Team-Fungus-main/model_training/data'

# This function removes 'DataFolder/' from the start of the filename if present.
def clean_filename(filename):
    if isinstance(filename, str) and 'DataFolder/' in filename:
        return filename.split('DataFolder/')[-1]
    return filename

# Hyperparameters (can be shared or customized per model)
batch_size = 16
learning_rate = 2e-4
weight_decay = 1e-8
epochs = 5
device = 'cuda' if torch.cuda.is_available() else 'cpu'
max_grad_norm = 100
epochs_warmup = 1

def train_model_on_dataset(model_id, train_metadata_file, test_metadata_file, train_data_dir, test_data_dir, output_checkpoint_name):
    print(f"\n--- Starting training for Model: {model_id} ---")

    # Load metadata DataFrames for the current dataset
    # The metadata files are now inside the specific bias folder
    train_df = pd.read_csv(os.path.join(DATA_ROOT, train_metadata_file))
    test_df = pd.read_csv(os.path.join(DATA_ROOT, test_metadata_file))

    # Clean filenames
    train_df['Filename'] = train_df['Filename'].apply(clean_filename)
    test_df['Filename'] = test_df['Filename'].apply(clean_filename)

    # Encode categorical data into numbers (separate encoder for each dataset if classes differ)
    enc = sklearn.preprocessing.LabelEncoder()
    train_df['state'] = train_df.apply(datarow_to_state, axis=1)
    test_df['state'] = test_df.apply(datarow_to_state, axis=1)

    enc.fit(train_df.state)
    # Ensure all possible states are covered by the encoder, even if not in current train_df
    enc.classes_ = np.array(Humanoid.get_all_states(), dtype=object)
    train_df.state = enc.transform(train_df.state)
    test_df.state = enc.transform(test_df.state)

    # Dataset and DataLoader Initialization for the current dataset
    # The image datasets are now inside the specific bias folder
    train_ds = Dataset(train_df, train_transform, base_dir=os.path.join(DATA_ROOT, train_data_dir))
    val_ds = Dataset(test_df, val_transform, base_dir=os.path.join(DATA_ROOT, test_data_dir))

    loader_train = torch.utils.data.DataLoader(train_ds, batch_size=batch_size,
                                             num_workers=0, pin_memory=False, shuffle=True, drop_last=True)
    loader_val = torch.utils.data.DataLoader(val_ds, batch_size=batch_size,
                                           num_workers=0, pin_memory=False)

    class_weights = sklearn.utils.class_weight.compute_class_weight('balanced',
                                                                    classes=np.unique(train_df.state),
                                                                    y=train_df.state)
    class_weights = torch.tensor(class_weights, dtype=torch.float).to(device)

    num_classes = len(enc.classes_)
    model = DefaultCNN(num_classes_=num_classes)
    model.to(device)

    # Load saved weights if available for THIS model
    checkpoint_path = output_checkpoint_name
    if os.path.exists(checkpoint_path):
        print(f"Loading model weights from {checkpoint_path} for {model_id}...")
        try:
            state_dict = torch.load(checkpoint_path, map_location=device)
            model.load_state_dict(state_dict)
            print(f"Model weights for {model_id} loaded successfully.")
        except Exception as e:
            print(f"Error loading model weights for {model_id}: {e}")
            # Decide if you want to exit or continue with fresh weights
    else:
        print(f"No checkpoint found at {checkpoint_path} for {model_id}. Starting training from scratch.")

    optimizer = torch.optim.AdamW(model.parameters(), lr=learning_rate, weight_decay=weight_decay)
    nbatch = len(loader_train)
    scheduler = CosineLRScheduler(optimizer,
                                  t_initial=epochs * nbatch,
                                  lr_min=1e-6,
                                  warmup_t=epochs_warmup * nbatch,
                                  warmup_lr_init=1e-6,
                                  warmup_prefix=True)
    criterion = nn.CrossEntropyLoss(weight=class_weights)

    # Evaluation function (can be nested or passed model/loader)
    def evaluate(model, loader_val_local, criterion_local):
        was_training = model.training
        model.eval()

        loss_sum = 0.0
        n_sum = 0
        y_all = []
        y_pred_all = []
        for img, y in loader_val_local:
            n = y.size(0)
            img = img.to(device)
            y = y.to(device)

            with torch.no_grad():
                y_pred = model(img)
            loss = criterion_local(y_pred, y)

            n_sum += n
            loss_sum += n * loss.item()

            y_all.append(y.cpu().detach().numpy())
            y_pred_all.append(torch.nn.functional.softmax(y_pred, 1).cpu().detach().numpy())

            del loss, y_pred, img, y
            gc.collect()

        loss_val = loss_sum / n_sum

        y = np.concatenate(y_all)
        y_pred = np.concatenate(y_pred_all)

        ret = {'loss': loss_val,
               'y': y,
               'y_pred': y_pred,}
        gc.collect()
        if was_training:
            model.train()
        return ret

    best_loss = 1000
    torch.cuda.empty_cache()
    for iepoch in range(epochs):
        model.train()
        for ibatch, (img, y) in tqdm(enumerate(loader_train), desc=f"Training {model_id} Epoch {iepoch+1}"):
            img = img.to(device)
            y = y.to(device)

            optimizer.zero_grad()

            y_pred = model(img)
            loss = criterion(y_pred, y)

            loss_train = loss.item()

            loss.backward()

            grad_norm = torch.nn.utils.clip_grad_norm_(model.parameters(), max_grad_norm)

            optimizer.step()

            scheduler.step(iepoch * nbatch + ibatch + 1)

            gc.collect()

        validation_results = evaluate(model, loader_val, criterion)
        print(f"Model {model_id} - Epoch {iepoch+1}/{epochs}, Validation Loss: {validation_results['loss']:.4f}")
        current_loss = validation_results['loss']
        if current_loss < best_loss:
            best_loss = current_loss
            torch.save(model.state_dict(), output_checkpoint_name)
            print(f"Model {model_id} saved: {output_checkpoint_name} with new best loss: {best_loss:.4f}")
        gc.collect()

    y_pred_classes = np.array([np.argmax(x) for x in validation_results['y_pred']])
    matrix = sklearn.metrics.confusion_matrix(validation_results['y'], y_pred_classes)
    sklearn.metrics.ConfusionMatrixDisplay(matrix, display_labels=enc.classes_).plot()
    plt.title(f'Confusion Matrix for Model {model_id}')
    # Ensure the CNN-logs directory exists
    os.makedirs('CNN-logs', exist_ok=True)
    plt.savefig(f'CNN-logs/{model_id}_cmatrix.png')
    plt.show()

    print(f"--- Training for Model: {model_id} complete ---")
    return model # Return the trained model if you need it later


# --- Main execution block to train multiple models ---
if __name__ == '__main__':
    # Define configurations for each model/dataset
    model_configs = [
        {
            'id': 'skinbias',
            # Adjusted paths to include the 'skinbias/' subfolder
            'train_metadata': 'skinbias/train_metadata.csv',
            'test_metadata': 'skinbias/test_metadata.csv',
            'train_data_dir': 'skinbias/train_dataset',
            'test_data_dir': 'skinbias/test_dataset',
            'checkpoint_name': 'baseline_skinbias.pth',
        },
        {
            'id': 'leftrightbias',
            # Adjusted paths to include the 'leftrightbias/' subfolder
            'train_metadata': 'leftrightbias/train_metadata.csv',
            'test_metadata': 'leftrightbias/test_metadata.csv',
            'train_data_dir': 'leftrightbias/train_dataset',
            'test_data_dir': 'leftrightbias/test_dataset',
            'checkpoint_name': 'baseline_leftrightbias.pth',
        },
    ]

    trained_models = {}
    for config in model_configs:
        trained_model = train_model_on_dataset(
            model_id=config['id'],
            train_metadata_file=config['train_metadata'],
            test_metadata_file=config['test_metadata'],
            train_data_dir=config['train_data_dir'],
            test_data_dir=config['test_data_dir'],
            output_checkpoint_name=config['checkpoint_name']
        )
        trained_models[config['id']] = trained_model

    print("\nAll models trained.")
    # You can now access trained_models['skinbias'], trained_models['leftrightbias'] etc.
    # for further evaluation or inference.