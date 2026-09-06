import torch
import torch.nn as nn
from torchvision import models, transforms
from PIL import Image

checkpoint = torch.load("paddy_model.pth", map_location="cpu")
classes = checkpoint["classes"]

model = models.mobilenet_v3_large()
model.classifier[3] = nn.Linear(model.classifier[3].in_features, len(classes))
model.load_state_dict(checkpoint["model_state"])
model.eval()

transform = transforms.Compose([
    transforms.Resize((240, 240)),
    transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
])

image_path = "t2.jpg"  # Ensure t2.jpg is placed in this folder
image = Image.open(image_path).convert("RGB")
tensor = transform(image).unsqueeze(0)

with torch.no_grad():
    outputs = model(tensor)
    probs = torch.nn.functional.softmax(outputs[0], dim=0)

top3_prob, top3_idx = torch.topk(probs, 3)

print("\n--- Model Predictions ---")
for i in range(3):
    print(f"{i+1}. {classes[top3_idx[i]]}: {top3_prob[i].item()*100:.2f}%")