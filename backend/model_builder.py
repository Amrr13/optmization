import torch
import torch.nn as nn

class DynamicCNN(nn.Module):
    def __init__(self, genes, input_shape=(3, 32, 32), num_classes=10):
        super(DynamicCNN, self).__init__()
        # genes: {'conv_layers': 2, 'kernel_size': 3, 'dropout': 0.2, 'fc_layers': 1, 'channels': 32}
        
        self.conv_blocks = nn.ModuleList()
        in_channels = input_shape[0]
        out_channels = genes.get('channels', 32)
        kernel_size = genes.get('kernel_size', 3)
        padding = kernel_size // 2
        
        current_size = input_shape[1] # assuming square images
        
        for i in range(genes.get('conv_layers', 2)):
            self.conv_blocks.append(nn.Conv2d(in_channels, out_channels, kernel_size, padding=padding))
            self.conv_blocks.append(nn.ReLU())
            self.conv_blocks.append(nn.MaxPool2d(2, 2))
            in_channels = out_channels
            out_channels *= 2
            current_size //= 2
            if current_size < 1:
                current_size = 1 # Prevent size from going to 0
        
        self.flatten = nn.Flatten()
        flattened_size = in_channels * current_size * current_size
        
        self.fc_blocks = nn.ModuleList()
        fc_in = flattened_size
        fc_out = 128
        
        for i in range(genes.get('fc_layers', 1)):
            self.fc_blocks.append(nn.Linear(fc_in, fc_out))
            self.fc_blocks.append(nn.ReLU())
            self.fc_blocks.append(nn.Dropout(genes.get('dropout', 0.2)))
            fc_in = fc_out
            fc_out = max(64, fc_out // 2)
            
        self.output_layer = nn.Linear(fc_in, num_classes)

    def forward(self, x):
        for layer in self.conv_blocks:
            x = layer(x)
        x = self.flatten(x)
        for layer in self.fc_blocks:
            x = layer(x)
        x = self.output_layer(x)
        return x

def build_model(genes, input_shape=(3, 32, 32), num_classes=10):
    return DynamicCNN(genes, input_shape, num_classes)
