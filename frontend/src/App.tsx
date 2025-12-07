import React, { useState, useCallback } from 'react';
import { Upload, RotateCcw, CheckCircle, AlertCircle } from 'lucide-react';
import './App.css';

interface DetectionResult {
  result: 'ai' | 'human';
  confidence: number;
  aiProbability: number;
  humanProbability: number;
  likelySource?: string;
}

function App() {
  const [image, setImage] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<DetectionResult | null>(null);
  const [dragActive, setDragActive] = useState(false);

  const handleDrag = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  }, []);

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFile(e.dataTransfer.files[0]);
    }
  }, []);

  const handleFileInput = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      handleFile(e.target.files[0]);
    }
  };

  const handleFile = async (file: File) => {
    // Validate file type
    if (!file.type.startsWith('image/')) {
      alert('Please upload an image file');
      return;
    }

    // Validate file size (10MB max)
    if (file.size > 10 * 1024 * 1024) {
      alert('File size must be less than 10MB');
      return;
    }

    // Show image preview
    const reader = new FileReader();
    reader.onload = (e) => {
      setImage(e.target?.result as string);
    };
    reader.readAsDataURL(file);

    // Send to backend
    setLoading(true);
    setResult(null);

    const formData = new FormData();
    formData.append('image', file);

    try {
      const response = await fetch('http://localhost:8000/api/detect', {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        throw new Error('Detection failed');
      }

      const data = await response.json();
      
      // Simulate slight delay for smooth animation
      setTimeout(() => {
        setResult(data);
        setLoading(false);
      }, 500);
    } catch (error) {
      console.error('Error:', error);
      alert('Failed to detect image. Make sure the backend is running.');
      setLoading(false);
    }
  };

  const handleReset = () => {
    setImage(null);
    setResult(null);
    setLoading(false);
  };

  return (
    <div className="app">
      <header className="header">
        <div className="beta-badge">BETA</div>
        <div className="logo">TrueCanvas</div>
      </header>

      <main className="main">
        <h1 className="title">Check if image is AI-generated</h1>

        <div className="content">
          {/* Upload Area */}
          <div className="upload-section">
            {!image ? (
              <div
                className={`upload-area ${dragActive ? 'drag-active' : ''}`}
                onDragEnter={handleDrag}
                onDragLeave={handleDrag}
                onDragOver={handleDrag}
                onDrop={handleDrop}
              >
                <input
                  type="file"
                  id="file-input"
                  accept="image/*"
                  onChange={handleFileInput}
                  style={{ display: 'none' }}
                />
                <label htmlFor="file-input" className="upload-label">
                  <Upload className="upload-icon" size={48} />
                  <p className="upload-text">
                    Drop image here or <span className="upload-link">browse</span>
                  </p>
                  <p className="upload-hint">Supports JPG, PNG, WebP (max 10MB)</p>
                </label>
              </div>
            ) : (
              <div className="image-preview">
                <img src={image} alt="Uploaded" />
              </div>
            )}
          </div>

          {/* Results Area */}
          {(loading || result) && (
            <div className="results-section">
              {loading ? (
                <div className="loading">
                  <div className="spinner" />
                  <p>Analyzing image...</p>
                </div>
              ) : result ? (
                <div className="result-card">
                  <div className="result-header">
                    {result.result === 'human' ? (
                      <CheckCircle className="result-icon human" size={32} />
                    ) : (
                      <AlertCircle className="result-icon ai" size={32} />
                    )}
                    <h2 className="result-title">
                      {result.result === 'human'
                        ? "We're quite confident that NO AI was used"
                        : "This appears to be AI-generated"}
                    </h2>
                  </div>

                  {/* Confidence Gauge */}
                  <div className="confidence-gauge">
                    <svg viewBox="0 0 200 120" className="gauge-svg">
                      {/* Background arc */}
                      <path
                        d="M 20 100 A 80 80 0 0 1 180 100"
                        fill="none"
                        stroke="#e5e7eb"
                        strokeWidth="16"
                        strokeLinecap="round"
                      />
                      {/* Colored gradient arc */}
                      <defs>
                        <linearGradient id="gaugeGradient" x1="0%" y1="0%" x2="100%" y2="0%">
                          <stop offset="0%" stopColor="#ef4444" />
                          <stop offset="50%" stopColor="#f59e0b" />
                          <stop offset="100%" stopColor="#10b981" />
                        </linearGradient>
                      </defs>
                      <path
                        d="M 20 100 A 80 80 0 0 1 180 100"
                        fill="none"
                        stroke="url(#gaugeGradient)"
                        strokeWidth="16"
                        strokeLinecap="round"
                        strokeDasharray="251.2"
                        strokeDashoffset={251.2 - (251.2 * result.confidence) / 100}
                        className="gauge-fill"
                      />
                      {/* Needle */}
                      <circle cx="100" cy="100" r="8" fill="#1f2937" />
                      <line
                        x1="100"
                        y1="100"
                        x2={100 + 70 * Math.cos((Math.PI * (result.confidence / 100)))}
                        y2={100 - 70 * Math.sin((Math.PI * (result.confidence / 100)))}
                        stroke="#1f2937"
                        strokeWidth="3"
                        strokeLinecap="round"
                      />
                    </svg>
                    <div className="confidence-value">
                      <div className="confidence-number">{result.confidence.toFixed(1)}%</div>
                      <div className="confidence-label">Confidence</div>
                    </div>
                  </div>

                  {/* Detailed Results */}
                  <div className="result-details">
                    <div className="detail-row">
                      <span className="detail-label">AI Probability:</span>
                      <span className="detail-value">{result.aiProbability.toFixed(1)}%</span>
                    </div>
                    <div className="detail-row">
                      <span className="detail-label">Human Probability:</span>
                      <span className="detail-value">{result.humanProbability.toFixed(1)}%</span>
                    </div>
                    {result.likelySource && (
                      <div className="detail-row">
                        <span className="detail-label">Likely Source:</span>
                        <span className="detail-value source">{result.likelySource}</span>
                      </div>
                    )}
                  </div>
                </div>
              ) : null}
            </div>
          )}
        </div>

        {image && (
          <button className="reset-button" onClick={handleReset}>
            <RotateCcw size={20} />
            RESET
          </button>
        )}
      </main>

      <footer className="footer">
        <p className="disclaimer">
          Results are probabilistic and should be used as guidance, not definitive proof.
          Accuracy may vary based on image quality and generation method.
        </p>
      </footer>
    </div>
  );
}

export default App;
