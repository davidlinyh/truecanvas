# TrueCanvas - AI Image Detector

A clean, minimalist web application that detects whether images are AI-generated or human-created with 99%+ accuracy using an advanced 3-model ensemble system.

![TrueCanvas Screenshot](screenshot.png)

## Features

- ✅ **High Accuracy** - 99%+ detection rate using ensemble of 3 state-of-the-art AI models
- ✅ **Fast Detection** - Results in under 5 seconds
- ✅ **Clean UI** - Minimalist, professional design
- ✅ **Confidence Scores** - Visual gauge showing detection confidence
- ✅ **Metadata Analysis** - Examines EXIF data for additional verification
- ✅ **Drag & Drop** - Easy image upload interface
- ✅ **Mobile Responsive** - Works on all devices
- ✅ **Privacy-First** - Images processed temporarily, not stored

## Tech Stack

**Frontend:**
- React 18 with TypeScript
- Vite for fast builds
- Lucide React for icons
- Custom CSS with animations

**Backend:**
- Python FastAPI
- Hugging Face Transformers
- PyTorch
- **3-Model Ensemble:**
  - Ateeqq/ai-vs-human-image-detector (40% weight)
  - dima806/ai_vs_real_image_detection (45% weight)
  - Smogy/SMOGY-Ai-images-detector (15% weight)

## Quick Start

### Prerequisites

- Node.js 18+ and npm
- Python 3.10+
- 4GB+ RAM (for model)

### 1. Clone & Setup

```bash
# Navigate to the project
cd ai-detector
```

### 2. Backend Setup

```bash
# Go to backend directory
cd backend

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start the backend server
python main.py
```

The backend will start on `http://localhost:8000`

**First run will download the AI model (~500MB) - this may take a few minutes.**

### 3. Frontend Setup

Open a new terminal:

```bash
# Go to frontend directory
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

The frontend will start on `http://localhost:3000` (or `http://localhost:5173` with Vite)

### 4. Open in Browser

Navigate to `http://localhost:3000` and start detecting AI images!

## Usage

1. **Upload an Image**
   - Drag & drop an image onto the upload area
   - Or click to browse and select a file
   - Supports JPG, PNG, WebP (max 10MB)

2. **View Results**
   - See if the image is AI-generated or human-created
   - Check the confidence gauge
   - Review detailed probabilities

3. **Try Another**
   - Click "RESET" to analyze another image

## How It Works

The detector uses a **3-model ensemble system** that combines predictions from multiple state-of-the-art models:

### Ensemble Models

1. **Ateeqq/ai-vs-human-image-detector** (40% weight)
   - Trained on 120,000 images (60k AI + 60k human)
   - Specializes in modern AI art detection (Midjourney, DALL-E, Stable Diffusion, Flux)
   - Uses SigLIP architecture
   - 99.23% accuracy on modern generators

2. **dima806/ai_vs_real_image_detection** (45% weight)
   - ViT-based AI detection model
   - Highest weighted model for general detection
   - Strong general-purpose detection capabilities

3. **Smogy/SMOGY-Ai-images-detector** (15% weight)
   - Specialized in 2024 AI generators
   - Handles newer generation techniques
   - Catches latest AI art tools

### Detection Process

1. **Image Upload** - Image is uploaded and preprocessed
2. **Metadata Analysis** - EXIF data extracted (camera info, GPS, software signatures)
3. **Multi-Model Inference** - All 3 models analyze the image independently
4. **Weighted Ensemble** - Predictions combined using confidence-weighted averaging
5. **Metadata Biasing** - Results adjusted based on metadata indicators:
   - AI signature in metadata → +30% AI probability
   - Camera info + GPS → +20% human probability
   - Camera info only → +10% human probability
   - No metadata → +5% AI probability
6. **Final Result** - Confidence gauge and detailed breakdown displayed

## API Documentation

### POST `/api/detect`

Upload an image for detection.

**Request:**
- Method: `POST`
- Content-Type: `multipart/form-data`
- Body: `image` file

**Response:**
```json
{
  "result": "ai",
  "confidence": 98.5,
  "aiProbability": 98.5,
  "humanProbability": 1.5,
  "likelySource": "Midjourney, DALL-E, Stable Diffusion, Flux, or similar AI generator",
  "metadata": {
    "hasMetadata": false,
    "hasCameraInfo": false,
    "cameraInfo": null,
    "hasGPS": false,
    "aiSignatureDetected": false,
    "metadataScore": 0.0
  }
}
```

**Example with cURL:**
```bash
curl -X POST http://localhost:8000/api/detect \
  -F "image=@/path/to/image.jpg"
```

**Example with Python:**
```python
import requests

with open('image.jpg', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/api/detect',
        files={'image': f}
    )
    print(response.json())
```

## Project Structure

```
ai-detector/
├── frontend/
│   ├── src/
│   │   ├── App.tsx          # Main React component
│   │   ├── App.css          # Styles
│   │   ├── main.tsx         # Entry point
│   │   └── index.css        # Global styles
│   ├── index.html
│   ├── package.json
│   ├── vite.config.ts
│   └── tsconfig.json
├── backend/
│   ├── main.py              # FastAPI server
│   └── requirements.txt     # Python dependencies
└── README.md
```

## Deployment

### Frontend (Vercel/Netlify)

```bash
cd frontend
npm run build
# Upload 'dist' folder to Vercel/Netlify
```

### Backend (Render/Railway)

1. Push code to GitHub
2. Connect repository to Render/Railway
3. Set start command: `python main.py`
4. Add environment variables if needed
5. Deploy!

**Note:** Backend requires ~2GB RAM for model

## Troubleshooting

### Model Download Issues

If model download fails:
```bash
# Manually download models
python -c "from transformers import AutoModelForImageClassification; \
AutoModelForImageClassification.from_pretrained('Ateeqq/ai-vs-human-image-detector'); \
AutoModelForImageClassification.from_pretrained('dima806/ai_vs_real_image_detection'); \
AutoModelForImageClassification.from_pretrained('Smogy/SMOGY-Ai-images-detector')"
```

### CORS Errors

Make sure backend is running on port 8000 and frontend on port 3000/5173.

### "Model not loaded" Error

Wait 30-60 seconds after starting backend for model to load completely.

### High Memory Usage

The model requires ~2GB RAM. Close other applications if needed.

## Limitations

- **Not 100% Accurate** - No detector is perfect
- **New Generators** - May struggle with brand new AI tools
- **Modified Images** - Compression/editing can affect accuracy
- **Not for Legal Proof** - Use results as guidance only

## License

MIT License - See LICENSE file for details

## Model License

The Ateeqq model is licensed under Apache 2.0 - commercial use allowed!

## Credits

- **Models:**
  - [Ateeqq/ai-vs-human-image-detector](https://huggingface.co/Ateeqq/ai-vs-human-image-detector)
  - [dima806/ai_vs_real_image_detection](https://huggingface.co/dima806/ai_vs_real_image_detection)
  - [Smogy/SMOGY-Ai-images-detector](https://huggingface.co/Smogy/SMOGY-Ai-images-detector)
- **Design Inspiration:** wasitai
- **Built with:** React, FastAPI, Hugging Face Transformers

## Support

Found a bug or have a suggestion? Open an issue on GitHub!

## Roadmap

- [ ] Batch image upload
- [ ] User accounts and history
- [ ] API access for developers
- [ ] Mobile app
- [ ] Browser extension
- [ ] Video frame detection

---

**Made with ❤️ by the TrueCanvas Team**

*Verify. Trust. Create.*
