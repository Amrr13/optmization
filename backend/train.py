import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, random_split
from torchvision import datasets, transforms
from model_builder import build_model
import os

def train_and_evaluate(genes, dataset_path, epochs=3):
    # genes should have lr, etc.
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    
    transform = transforms.Compose([
        transforms.Resize((32, 32)),
        transforms.ToTensor(),
        transforms.Normalize((0.5,), (0.5,))
    ])
    
    try:
        # Load dataset
        full_dataset = datasets.ImageFolder(root=dataset_path, transform=transform)
        num_classes = len(full_dataset.classes)
        input_shape = (3, 32, 32) # Assuming RGB
        
        train_size = int(0.8 * len(full_dataset))
        val_size = len(full_dataset) - train_size
        train_dataset, val_dataset = random_split(full_dataset, [train_size, val_size])
        
        train_loader = DataLoader(train_dataset, batch_size=32, shuffle=True)
        val_loader = DataLoader(val_dataset, batch_size=32, shuffle=False)
        
        model = build_model(genes, input_shape=input_shape, num_classes=num_classes).to(device)
        
        criterion = nn.CrossEntropyLoss()
        lr = genes.get('learning_rate', 0.001)
        optimizer = optim.Adam(model.parameters(), lr=lr)
        
        best_val_acc = 0.0
        
        for epoch in range(epochs):
            model.train()
            for images, labels in train_loader:
                images, labels = images.to(device), labels.to(device)
                optimizer.zero_grad()
                outputs = model(images)
                loss = criterion(outputs, labels)
                loss.backward()
                optimizer.step()
                
            model.eval()
            correct = 0
            total = 0
            with torch.no_grad():
                for images, labels in val_loader:
                    images, labels = images.to(device), labels.to(device)
                    outputs = model(images)
                    _, predicted = torch.max(outputs.data, 1)
                    total += labels.size(0)
                    correct += (predicted == labels).sum().item()
                    
            val_acc = 100 * correct / total if total > 0 else 0
            if val_acc > best_val_acc:
                best_val_acc = val_acc
                
        # Save model weights to a file (optional, maybe return the state dict or save it here)
        return best_val_acc, model
        
    except Exception as e:
        print(f"Error in training: {e}")
        return 0.0, None
