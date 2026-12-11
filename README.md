# Discord Spam Detection Bot

A Discord bot that flags spam using a trained text-classification model and checks for message flooding and suspicious links. Moderators can submit labeled examples to improve the model.

## Project layout

```text
MY7HR1L/
├── bot.py
├── train.py
├── retrain.py
├── update_model.py
├── spam_dataset.csv
├── spam_model.pkl
├── dataset origins.txt
├── requirements.txt
├── .env.example
└── .gitignore
```

`feedback.csv` and temporary retraining outputs are ignored by Git. The active `spam_model.pkl` stays visible to Git because the bot needs it to run.

## Setup

Run these commands from the project directory:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Set `DISCORD_TOKEN` in `.env`. Enable the **Message Content Intent** for the bot in the Discord Developer Portal, and invite it with permission to view/send messages and manage messages.

If `spam_model.pkl` is not present, train it from the included dataset:

```powershell
python train.py
```

Then start the bot:

```powershell
python bot.py
```

## Moderator feedback and retraining

Moderators with **Manage Messages** permission can use `/reportspam` and `/reportnormal` to save labeled messages to the local `feedback.csv`. Retrain and promote the updated model from the project directory:

```powershell
python retrain.py
python update_model.py
```

