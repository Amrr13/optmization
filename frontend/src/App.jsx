import React, { useState } from 'react';
import UploadDataset from './components/UploadDataset';
import Dashboard from './components/Dashboard';
import ModelVisualizer from './components/ModelVisualizer';
import { Cpu } from 'lucide-react';
import './index.css';

function App() {
  const [datasetPath, setDatasetPath] = useState(null);

  return (
    <div className="app-container">
      <header>
        <h1 style={{display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '12px'}}>
          <Cpu size={40} color="#3b82f6" />
          NeuralGen AutoML
        </h1>
        <p className="subtitle">Evolutionary Neural Network Architecture Search</p>
      </header>

      <main style={{display: 'flex', flexDirection: 'column', gap: '32px'}}>
        {!datasetPath ? (
          <UploadDataset onUploadSuccess={(path) => setDatasetPath(path)} />
        ) : (
          <>
            <Dashboard datasetPath={datasetPath} />
            <ModelVisualizer />
          </>
        )}
      </main>
    </div>
  );
}

export default App;
