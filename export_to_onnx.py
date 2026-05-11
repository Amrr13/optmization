import torch
import sys
import os

# Add the backend folder to the path so we can import model_builder
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))
from model_builder import build_model

# ==========================================
# 1. CONFIGURATION
# ==========================================
best_genes = {
    'conv_layers': 3,
    'channels': 16,
    'kernel_size': 3,
    'fc_layers': 1,
    'dropout': 0.3,
    'learning_rate': 0.001
}

MODEL_WEIGHTS_PATH = 'backend/models_saved/run_4_gen_5_ind_0.pt'
ONNX_OUTPUT_PATH = 'best_model.onnx'
NUM_CLASSES = 1

# ==========================================
# 2. LOAD & EXPORT
# ==========================================
def export_model_to_onnx():
    device = torch.device('cpu') # Exporting on CPU is standard

    # 1. Build the exact architecture
    model = build_model(best_genes, input_shape=(3, 32, 32), num_classes=NUM_CLASSES)

    # 2. Load the trained PyTorch weights
    model.load_state_dict(torch.load(MODEL_WEIGHTS_PATH, map_location=device))
    model.eval()

    # 3. Create a dummy input tensor with the correct shape (Batch Size, Channels, Height, Width)
    dummy_input = torch.randn(1, 3, 32, 32)

    # 4. Export to ONNX format
    torch.onnx.export(
        model, 
        dummy_input, 
        ONNX_OUTPUT_PATH, 
        export_params=True,
        opset_version=11,          # Standard ONNX opset version
        do_constant_folding=True,  # Optimize constant operations
        input_names=['input'],     # Name for input tensor
        output_names=['output'],   # Name for output tensor
        dynamic_axes={'input': {0: 'batch_size'}, 'output': {0: 'batch_size'}} # Support variable batch sizes
    )
    
    print(f"Success! Model exported as a portable ONNX file: {ONNX_OUTPUT_PATH}")

if __name__ == "__main__":
    export_model_to_onnx()
