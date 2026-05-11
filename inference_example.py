import torch
from torchvision import transforms
from PIL import Image
import sys
import os

# Add the backend folder to the path so we can import model_builder
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))
from model_builder import build_model

# ==========================================
# 1. CONFIGURATION
# ==========================================

# Replace this with the genes of the best model from the Dashboard
best_genes = {
    'conv_layers': 3,
    'channels': 16,
    'kernel_size': 3,
    'fc_layers': 1,
    'dropout': 0.3,
    'learning_rate': 0.001
}

# Replace this with the path to the best model's saved weights
MODEL_WEIGHTS_PATH = 'backend/models_saved/run_4_gen_5_ind_0.pt'

# Number of classes in your dataset (matches the training dataset)
NUM_CLASSES = 1 

# ==========================================
# 2. LOAD MODEL
# ==========================================
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

# Rebuild the dynamic architecture
print("Building architecture...")
model = build_model(best_genes, input_shape=(3, 32, 32), num_classes=NUM_CLASSES)

# Load the trained weights
print(f"Loading weights from {MODEL_WEIGHTS_PATH}...")
model.load_state_dict(torch.load(MODEL_WEIGHTS_PATH, map_location=device))
model.to(device)
model.eval()

# ==========================================
# 3. MAKE PREDICTIONS
# ==========================================
def predict_image(image_path):
    # Standard transform used during training
    transform = transforms.Compose([
        transforms.Resize((32, 32)),
        transforms.ToTensor(),
        transforms.Normalize((0.5,), (0.5,))
    ])
    
    # Load and preprocess image
    img = Image.open(image_path).convert('RGB')
    input_tensor = transform(img).unsqueeze(0).to(device)
    
    # Predict
    with torch.no_grad():
        outputs = model(input_tensor)
        probabilities = torch.nn.functional.softmax(outputs[0], dim=0)
        predicted_class_idx = torch.argmax(probabilities).item()
        confidence = probabilities[predicted_class_idx].item()
        
    return predicted_class_idx, confidence

if __name__ == "__main__":
    # Create a dummy noisy image to test the inference
    import numpy as np
    dummy_img = Image.fromarray(np.random.randint(0, 255, (32, 32, 3), dtype=np.uint8))
    dummy_img.save("dummy_test.jpg")
    
    class_idx, conf = predict_image("dummy_test.jpg")
    print(f"Predicted Class ID: {class_idx} with confidence {conf*100:.2f}%")
    print("Model loaded successfully and is ready for inference!")
