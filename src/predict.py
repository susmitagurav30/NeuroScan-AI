
from pathlib import Path
import json

import torch
from PIL import Image
from torchvision import models, transforms


import torch.nn as nn


# -----------------------------------------
# Custom CNN  Architecture
# -----------------------------------------

class CustomCNNV2(nn.Module):

    def __init__(self, num_classes=4):
        super(CustomCNNV2, self).__init__()

        self.features = nn.Sequential(
            nn.Conv2d(3, 32, 3, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2, 2),

            nn.Conv2d(32, 64, 3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2, 2),

            nn.Conv2d(64, 128, 3, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2, 2),

            nn.Conv2d(128, 256, 3, padding=1),
            nn.BatchNorm2d(256),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2, 2)
        )

        self.pool = nn.AdaptiveAvgPool2d((1, 1))

        self.classifier = nn.Sequential(
            nn.Flatten(),
            nn.Dropout(0.4),
            nn.Linear(256, num_classes)
        )

    def forward(self, x):
        x = self.features(x)
        x = self.pool(x)
        x = self.classifier(x)
        return x

# -----------------------------------------
# 1. Project paths
# -----------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent
MODEL_DIR = PROJECT_DIR / "models"

DEVICE = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)

MODEL_PATH = MODEL_DIR / "resnet18_finetuned_best.pth"


# -----------------------------------------
# 2. Load fine-tuned model checkpoint
# -----------------------------------------

checkpoint = torch.load(
    MODEL_PATH,
    map_location="cpu",
    weights_only=True
)

CLASS_NAMES = checkpoint["classes"]
IMAGE_SIZE = checkpoint.get("image_size", 224)

# Recreate the same four-class ResNet18 architecture.
model = models.resnet18(
    weights=None,
    num_classes=len(CLASS_NAMES)
)

model.load_state_dict(
    checkpoint["model_state_dict"],
    strict=True
)

model = model.to(DEVICE).eval()


# -----------------------------------------
# Load Custom CNN Model
# -----------------------------------------

CNN_V2_PATH = (
    PROJECT_DIR
    / "cnn_v2_checkpoints"
    / "custom_cnn_v2_best.pth"
)

cnn_checkpoint = torch.load(
    CNN_V2_PATH,
    map_location="cpu",
    weights_only=False
)

cnn_v2_model = CustomCNNV2(num_classes=len(CLASS_NAMES))

cnn_v2_model.load_state_dict(
    cnn_checkpoint["model_state_dict"],
    strict=True
)

cnn_v2_model = cnn_v2_model.to(DEVICE).eval()

print("Custom CNN loaded successfully!")



# -----------------------------------------
# 3. Image preprocessing
# Must match training preprocessing
# -----------------------------------------

transform = transforms.Compose([
    transforms.Resize((IMAGE_SIZE, IMAGE_SIZE)),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])


# -----------------------------------------
# 4. Prediction function
# -----------------------------------------

def predict_image(image_path):
    """Classify an image into a dataset category."""

    image_path = Path(image_path)

    if not image_path.is_file():
        raise FileNotFoundError(
            f"Image file not found: {image_path}"
        )

    with Image.open(image_path) as image:
        image = image.convert("RGB")
        image_tensor = transform(image).unsqueeze(0).to(DEVICE)

    with torch.inference_mode():
        logits = model(image_tensor)
        probabilities = torch.softmax(logits, dim=1)[0]

    predicted_index = int(probabilities.argmax().item())

    return {
        "predicted_class": CLASS_NAMES[predicted_index],
        "confidence": round(
            probabilities[predicted_index].item() * 100, 2
        ),
        "class_probabilities": {
            name: round(probabilities[i].item() * 100, 2)
            for i, name in enumerate(CLASS_NAMES)
        },
        "notice": (
            "Educational image classification only; "
            "not a medical diagnosis."
        )
    }


# -----------------------------------------
# 5. Test model loading
# -----------------------------------------

if __name__ == "__main__":
    print("Fine-tuned model loaded successfully!")
    print("Classes:", CLASS_NAMES)
    print("Image size:", IMAGE_SIZE)
    print("Device:", DEVICE)

# -----------------------------------------
# Custom CNN Prediction Function
# -----------------------------------------

def predict_image_v2(image_path):
    """Classify an MRI image using Custom CNN V2."""

    image_path = Path(image_path)

    if not image_path.is_file():
        raise FileNotFoundError(
            f"Image not found: {image_path}"
        )

    with Image.open(image_path) as image:
        image = image.convert("RGB")
        image_tensor = transform(image).unsqueeze(0).to(DEVICE)

    with torch.inference_mode():
        logits = cnn_v2_model(image_tensor)
        probabilities = torch.softmax(logits, dim=1)[0]

    predicted_index = int(probabilities.argmax().item())

    return {
        "predicted_class": CLASS_NAMES[predicted_index],

        "confidence": round(
            probabilities[predicted_index].item() * 100, 2
        ),

        "class_probabilities": {
            name: round(probabilities[i].item() * 100, 2)
            for i, name in enumerate(CLASS_NAMES)
        },

        "notice": (
            "Educational AI prediction only. "
            "Not a medical diagnosis."
        )
    }
