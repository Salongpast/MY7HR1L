
import joblib
import os
import shutil

# Check if the new model exists
if not os.path.exists("spam_model_new.pkl"):
    print("New model not found!")
    exit()

# Back up the old model
if os.path.exists("spam_model.pkl"):
    shutil.copy2(
        "spam_model.pkl",
        "spam_model_backup.pkl"
    )

# Replace old model with new model
shutil.copy2(
    "spam_model_new.pkl",
    "spam_model.pkl"
)

print("Model successfully updated!")
