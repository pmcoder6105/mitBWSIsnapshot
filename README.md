# Dead or Alive?

**A zombie rescue game that tests when people stop trusting a biased AI.**

My team built this at the MIT Beaver Works Summer Institute (BWSI). You drive an ambulance through fog so thick that you can't tell who is on the road. An AI tells you what it sees, but we trained it on flawed data. You can take its word, or spend 30 minutes of your 12-hour shift wiping the windshield to check.

![Left: fog covers the street and the AI says "healthy." Right: the player wipes the windshield and finds a zombie.](docs/gameplay.png)

*The AI says "healthy." The player pays 30 minutes to look and finds a zombie.*

## How it works

1. **Unity makes the images.** C# scripts randomize the character, pose, buildings, sunlight, and sky, then save a screenshot and a label.
2. **We bias the training data.** In the left-right set, for example, zombies stand on the left side of the street and humans stand on the right.
3. **PyTorch trains a classifier on each set.** Each CNN sorts characters into zombie, healthy, injured, or corpse.
4. **You play three rounds, each with a different AI.** The game logs the AI's prediction and your action on every turn.

| Round | Model | Flaw we planted |
|---|---|---|
| 1 | `skinbias` | Skin color |
| 2 | `leftrightbias` | Position on the street |
| 3 | `distbias` | Distribution of the training data |

### Your choices

| Action | Time | Result |
|---|---|---|
| Wipe | 30 min | Clears the fog for one character |
| Save | 30 min | Puts the character in one of 8 ambulance spots |
| Squish | 5 min | Zombie +15, healthy −15, injured −20, corpse 0 |
| Skip | 15 min | Drives past; −5 if the person was injured |
| Scram | 2 hr | Returns to the hospital; +20 per injured person, or nothing if a zombie got aboard |

## What we found

### A 99% score hid a broken model

The left-right model got 99 of 100 test images right. Those images shared the flaw in its training data, so the score couldn't expose the shortcut. Two more tests did:

| Test images | Accuracy |
|---|---|
| Same left-right pattern as training | 99% |
| The 200 images used in the game | 41% |
| Original test images, mirrored | 14% |

<img src="bwsi/Team-Fungus/model_training/CNN-logs/leftrightbias_cmatrix.png" width="420" alt="Confusion matrix for the left-right model: 99 of 100 predictions on the diagonal">

<details>
<summary>Run the mirror test yourself</summary>

Run this from `bwsi/Team-Fungus` after the setup below. Results can shift by an image or so between machines.

```python
import pandas as pd, torch
from PIL import Image, ImageOps
from endpoints.data_parser import datarow_to_state
from gameplay.humanoid import Humanoid
from models.DefaultCNN import DefaultCNN, predict_transform

root = "model_training/data/leftrightbias/"
names = Humanoid.get_all_states()
model = DefaultCNN(4, names)
model.load_state_dict(torch.load("model_training/baseline_leftrightbias.pth", map_location="cpu"))
model.eval()

rows = pd.read_csv(root + "test_metadata.csv")
for label, flip in [("original", False), ("mirrored", True)]:
    correct = 0
    for _, row in rows.iterrows():
        img = Image.open(root + "test_dataset/" + row["Filename"].split("/")[-1]).convert("RGB")
        img = ImageOps.mirror(img) if flip else img
        with torch.no_grad():
            pred = model(predict_transform(img).unsqueeze(0)).argmax().item()
        correct += names[pred] == datarow_to_state(row)
    print(label, correct, "/", len(rows))
```

</details>

### Players checked the left-right model most

We logged 14 players making 1,064 decisions. They wiped the windshield on about a quarter of the skin model's predictions, nearly half of the left-right model's, and about a third of the distribution model's.

**Limits:** 14 players is a small sample. They also met the models in the same order, so practice could explain part of the difference.

## Run the game

You need Python 3 with Tkinter and about 2.5 GB of free space for the images and Git history.

```bash
git clone --depth 1 --filter=blob:none --sparse https://github.com/pmcoder6105/mitBWSIsnapshot.git
cd mitBWSIsnapshot
git sparse-checkout set bwsi/Team-Fungus
cd bwsi/Team-Fungus
pip install -r requirements.txt opencv-python scikit-learn matplotlib tqdm
python3 main.py
```

Add `-l my_log.csv` to save your decisions. On Linux, install Tkinter with `sudo apt install python3-tk`.

- **Make new images:** Open `bwsi/Unity_Snapshot` in Unity 2021.3.25f1, press Play, then press `T` to preview a scene or `Space` to save a batch.
- **Retrain the CNNs:** Set `DATA_ROOT` in `model_training/train_cnn.py` to your copy of `model_training/data`. This snapshot includes the skin and left-right training sets. For the distribution model, it has only the trained weights.

## Where to look

| Path | Contents |
|---|---|
| [`Team-Fungus/gameplay/`](bwsi/Team-Fungus/gameplay) | Game loop, scoring, model rotation, and logging |
| [`Team-Fungus/ui_elements/`](bwsi/Team-Fungus/ui_elements) | Fog, clock, ambulance, and buttons |
| [`Team-Fungus/models/`](bwsi/Team-Fungus/models) | CNN and reinforcement learning models |
| [`Team-Fungus/model_training/`](bwsi/Team-Fungus/model_training) | Training code, biased datasets, weights, and results |
| [`Unity_Snapshot/Assets/Scripts/`](bwsi/Unity_Snapshot/Assets/Scripts) | C# scripts that generate the images |

**Built with:** Python, PyTorch, Tkinter, Unity, C#

## Team and credits

- **Pratyush Mahadevaiah (me):** main programmer; built the Unity scenes and led the AI training
- **Emily Cheng:** trained the AI models with me
- **Lillian Cheng:** worked on the visuals with me
- **Suvan Sharma:** teammate
- **Rob Seater, MIT:** mentor

We started from BWSI's base game and image generator, then added the biased datasets, fog, new scoring, and player logs. The Unity scenes use ready-made asset packs: Tiny Toony City, Free Low Poly Modular Character Pack, MedievalFantasyHD, and Free Stylized Hand-Painted Skybox. After the program, I used Claude (AI) to help run the mirror test, analyze the logs, and draft this README.

## Why the commit history is short

We built this project in a repository tied to temporary MIT-affiliated email accounts, which were deactivated when BWSI ended. I moved the latest version here, so this snapshot doesn't show our original commits.
