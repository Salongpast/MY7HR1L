
import joblib
import shutil
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODEL_DIR = PROJECT_ROOT / "models"
NEW_MODEL_PATH = MODEL_DIR / "spam_model_new.pkl"
MODEL_PATH = MODEL_DIR / "spam_model.pkl"
BACKUP_MODEL_PATH = MODEL_DIR / "spam_model_backup.pkl"

# Check if the new model exists
if not NEW_MODEL_PATH.exists():
    print("New model not found!")
    exit()

# Back up the old model
if MODEL_PATH.exists():
    shutil.copy2(
        MODEL_PATH,
        BACKUP_MODEL_PATH
    )

# Replace old model with new model
shutil.copy2(
    NEW_MODEL_PATH,
    MODEL_PATH
)

print("Model successfully updated!")
