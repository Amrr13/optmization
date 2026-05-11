import React, { useState, useRef } from 'react';
import { UploadCloud, File, CheckCircle } from 'lucide-react';
import axios from 'axios';

export default function UploadDataset({ onUploadSuccess }) {
  const [file, setFile] = useState(null);
  const [isDragging, setIsDragging] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const fileInputRef = useRef(null);

  const handleDragOver = (e) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = (e) => {
    e.preventDefault();
    setIsDragging(false);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      handleFileSelection(e.dataTransfer.files[0]);
    }
  };

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files.length > 0) {
      handleFileSelection(e.target.files[0]);
    }
  };

  const handleFileSelection = (selectedFile) => {
    if (selectedFile.name.endsWith('.zip')) {
      setFile(selectedFile);
    } else {
      alert("Please upload a .zip file containing your image dataset.");
    }
  };

  const handleUpload = async () => {
    if (!file) return;
    setIsUploading(true);
    
    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await axios.post('http://localhost:5000/api/dataset', formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        },
        onUploadProgress: (progressEvent) => {
          const percentCompleted = Math.round((progressEvent.loaded * 100) / progressEvent.total);
          setUploadProgress(percentCompleted);
        }
      });
      
      onUploadSuccess(response.data.path);
    } catch (error) {
      console.error("Upload failed", error);
      alert("Upload failed. Make sure backend is running.");
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <div className="glass-panel">
      <h2><UploadCloud /> Upload Dataset</h2>
      <p className="subtitle" style={{marginBottom: '20px'}}>Upload a ZIP file containing image folders (one folder per class).</p>
      
      {!file ? (
        <div 
          className={`upload-zone ${isDragging ? 'drag-active' : ''}`}
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
          onClick={() => fileInputRef.current.click()}
        >
          <UploadCloud className="upload-icon" />
          <h3>Drag & Drop your ZIP file here</h3>
          <p className="subtitle">or click to browse</p>
          <input 
            type="file" 
            ref={fileInputRef} 
            onChange={handleFileChange} 
            accept=".zip" 
            style={{display: 'none'}} 
          />
        </div>
      ) : (
        <div className="upload-zone" style={{padding: '30px 20px', cursor: 'default'}}>
          <File className="upload-icon" />
          <h3 style={{marginBottom: '10px'}}>{file.name}</h3>
          <p className="subtitle" style={{marginBottom: '20px'}}>{(file.size / 1024 / 1024).toFixed(2)} MB</p>
          
          <button 
            className="btn-primary" 
            onClick={handleUpload} 
            disabled={isUploading}
          >
            {isUploading ? (
              <><div className="loader"></div> Uploading {uploadProgress}%</>
            ) : (
              <><CheckCircle size={18} /> Confirm & Upload</>
            )}
          </button>
        </div>
      )}
    </div>
  );
}
