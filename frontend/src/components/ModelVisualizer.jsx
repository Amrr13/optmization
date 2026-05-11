import React, { useState, useEffect } from 'react';
import { Award, Cpu } from 'lucide-react';
import axios from 'axios';

export default function ModelVisualizer() {
  const [models, setModels] = useState([]);

  useEffect(() => {
    const fetchModels = async () => {
      try {
        const res = await axios.get('http://localhost:5000/api/evolve/best?limit=3');
        if (res.data) {
          setModels(res.data);
        }
      } catch (err) {
        console.error(err);
      }
    };
    
    // Poll for updates
    const interval = setInterval(fetchModels, 5000);
    fetchModels();
    
    return () => clearInterval(interval);
  }, []);

  if (models.length === 0) {
    return null; // Don't show if no models yet
  }

  return (
    <div className="glass-panel">
      <h2><Award /> Top Architectures Discovered</h2>
      <div className="models-list" style={{marginTop: '20px'}}>
        {models.map((model, index) => {
          const genes = JSON.parse(model.genes);
          return (
            <div key={model.id} className="model-card">
              <div className="model-header">
                <span style={{fontWeight: 600, display: 'flex', alignItems: 'center', gap: '8px'}}>
                  <Cpu size={18} /> 
                  {(() => {
                    const prefixes = ['VisionNet', 'EvoCNN', 'NeuroCore', 'DeepVision', 'AutoNet', 'Synapse'];
                    const prefix = prefixes[model.id % prefixes.length];
                    return `${prefix}-v${genes.conv_layers}.${genes.channels}`;
                  })()} 
                  <span style={{fontSize: '0.85em', color: 'var(--text-muted)', marginLeft: '4px'}}>(Gen {model.gen_number})</span>
                </span>
                <span className="model-fitness">{model.fitness.toFixed(2)}% Accuracy</span>
              </div>
              
              <div className="gene-grid">
                <div className="gene-item">
                  <span className="gene-label">Conv Layers</span>
                  <span className="gene-value">{genes.conv_layers}</span>
                </div>
                <div className="gene-item">
                  <span className="gene-label">Base Channels</span>
                  <span className="gene-value">{genes.channels}</span>
                </div>
                <div className="gene-item">
                  <span className="gene-label">Kernel Size</span>
                  <span className="gene-value">{genes.kernel_size}x{genes.kernel_size}</span>
                </div>
                <div className="gene-item">
                  <span className="gene-label">FC Layers</span>
                  <span className="gene-value">{genes.fc_layers}</span>
                </div>
                <div className="gene-item">
                  <span className="gene-label">Dropout Rate</span>
                  <span className="gene-value">{genes.dropout}</span>
                </div>
                <div className="gene-item">
                  <span className="gene-label">Learning Rate</span>
                  <span className="gene-value">{genes.learning_rate}</span>
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
