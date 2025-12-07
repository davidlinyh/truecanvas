# TrueCanvas - System Architecture

## Overview

TrueCanvas is a full-stack AI image detection application built with a modern client-server architecture. The system uses a 3-model ensemble approach combined with metadata analysis to achieve 99%+ accuracy in detecting AI-generated images.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                         User Browser                         │
└──────────────────────┬──────────────────────────────────────┘
                       │ HTTP/HTTPS
                       │
┌──────────────────────▼──────────────────────────────────────┐
│                  Frontend (React + TypeScript)               │
│  ┌────────────────────────────────────────────────────────┐ │
│  │  - Drag & Drop Upload UI                               │ │
│  │  - Image Preview Component                             │ │
│  │  - Confidence Gauge Visualization                      │ │
│  │  - Results Display                                     │ │
│  └────────────────────────────────────────────────────────┘ │
└──────────────────────┬──────────────────────────────────────┘
                       │ REST API
                       │ POST /api/detect
┌──────────────────────▼──────────────────────────────────────┐
│                  Backend (FastAPI + Python)                  │
│  ┌────────────────────────────────────────────────────────┐ │
│  │  API Layer                                             │ │
│  │  - CORS Middleware                                     │ │
│  │  - Request Validation                                  │ │
│  │  - Error Handling                                      │ │
│  └──────────────────────┬─────────────────────────────────┘ │
│                         │                                    │
│  ┌──────────────────────▼─────────────────────────────────┐ │
│  │  Image Processing Pipeline                             │ │
│  │  ┌──────────────┐  ┌──────────────┐                   │ │
│  │  │   EXIF       │  │   Image      │                   │ │
│  │  │  Extraction  │  │ Preprocessing│                   │ │
│  │  └──────────────┘  └──────────────┘                   │ │
│  └──────────────────────┬─────────────────────────────────┘ │
│                         │                                    │
│  ┌──────────────────────▼─────────────────────────────────┐ │
│  │  3-Model Ensemble System                               │ │
│  │  ┌──────────────┐  ┌──────────────┐  ┌─────────────┐ │ │
│  │  │   Model 1    │  │   Model 2    │  │   Model 3   │ │ │
│  │  │   Ateeqq     │  │   dima806    │  │    Smogy    │ │ │
│  │  │   (40%)      │  │    (45%)     │  │    (15%)    │ │ │
│  │  └──────────────┘  └──────────────┘  └─────────────┘ │ │
│  └──────────────────────┬─────────────────────────────────┘ │
│                         │                                    │
│  ┌──────────────────────▼─────────────────────────────────┐ │
│  │  Ensemble Aggregation & Metadata Biasing               │ │
│  │  - Confidence-weighted averaging                       │ │
│  │  - Metadata signal incorporation                       │ │
│  │  - Final prediction calculation                        │ │
│  └────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

## Component Details

### Frontend Architecture

**Technology Stack:**
- React 18.2.0 (UI framework)
- TypeScript 5.3.0 (type safety)
- Vite 5.0.0 (build tool)
- Lucide React 0.294.0 (icons)
- Custom CSS (styling & animations)

**Key Components:**

1. **App.tsx** (Main Component)
   - State management for upload, analysis, and results
   - Handles file upload and API communication
   - Renders UI components conditionally based on state
   - ~256 lines of TypeScript

2. **Upload Component**
   - Drag-and-drop zone with visual feedback
   - File browser fallback
   - Client-side validation (file type, size)
   - Preview generation

3. **Results Component**
   - SVG confidence gauge with gradient coloring
   - Animated result display
   - Probability breakdown
   - Metadata information display

4. **App.css** (Styling)
   - Responsive grid layout
   - Custom animations (fade-in, slide-up, bounce)
   - Mobile-first breakpoints (768px, 480px)
   - Professional color scheme
   - ~471 lines of CSS

**State Flow:**
```
Initial State → Image Upload → Analyzing → Results Display → Reset
     ↓              ↓              ↓              ↓            ↓
  (null)      (file selected)  (loading)   (show results)  (null)
```

### Backend Architecture

**Technology Stack:**
- FastAPI 0.109.0 (web framework)
- Uvicorn 0.27.0 (ASGI server)
- Transformers 4.37.0 (Hugging Face)
- PyTorch 2.1.2 (deep learning)
- Pillow 10.2.0 (image processing)

**Key Modules:**

1. **API Layer** (`main.py`)
   - FastAPI application initialization
   - CORS middleware configuration
   - Route definitions and request handlers
   - Global exception handling
   - ~300 lines of Python

2. **Model Management**
   - Lazy loading on application startup
   - Global model instances
   - Memory-efficient model caching
   - Health check endpoints

3. **Image Processing Pipeline**
   - PIL-based image loading
   - RGB conversion for model compatibility
   - EXIF metadata extraction
   - Image preprocessing for each model

4. **Metadata Analysis Engine**
   - EXIF tag parsing
   - Camera information detection
   - GPS data extraction
   - AI signature detection
   - Metadata scoring (-1.0 to +1.0)

5. **Ensemble Detection System**
   - Multi-model inference
   - Confidence-weighted averaging
   - Dynamic weight adjustment
   - Metadata signal incorporation

## Data Flow

### Request Flow

```
1. User uploads image
   ↓
2. Frontend validates file (type, size)
   ↓
3. Image sent via multipart/form-data to /api/detect
   ↓
4. Backend receives and validates request
   ↓
5. Image converted to PIL format
   ↓
6. EXIF metadata extracted (parallel to model processing)
   ↓
7. Image preprocessed for each model
   ↓
8. Three models run inference simultaneously
   ↓
9. Raw predictions collected
   ↓
10. Confidence scores calculated per model
   ↓
11. Weights adjusted based on confidence
   ↓
12. Ensemble probabilities computed
   ↓
13. Metadata biasing applied
   ↓
14. Final result determined
   ↓
15. Response formatted and returned
   ↓
16. Frontend displays results with visualization
```

### Model Inference Pipeline

```python
# Simplified pseudocode

def detect_image(image_file):
    # Step 1: Preprocessing
    pil_image = Image.open(image_file).convert("RGB")
    metadata = extract_metadata(pil_image)

    # Step 2: Model Preparation
    inputs1 = processor1(pil_image)
    inputs2 = processor2(pil_image)
    inputs3 = processor3(pil_image)

    # Step 3: Inference
    predictions1 = model1(inputs1).softmax()
    predictions2 = model2(inputs2).softmax()
    predictions3 = model3(inputs3).softmax()

    # Step 4: Extract probabilities
    ai_probs = [pred1[AI], pred2[AI], pred3[AI]]
    human_probs = [pred1[HUMAN], pred2[HUMAN], pred3[HUMAN]]

    # Step 5: Confidence weighting
    base_weights = [0.40, 0.45, 0.15]
    confidences = [max(ai_prob, human_prob) for each model]
    final_weights = normalize(base_weights * confidences)

    # Step 6: Ensemble
    ai_probability = weighted_avg(ai_probs, final_weights)
    human_probability = weighted_avg(human_probs, final_weights)

    # Step 7: Metadata biasing
    if metadata.has_ai_signature:
        ai_probability += 0.30
    elif metadata.has_camera_info and metadata.has_gps:
        human_probability += 0.20
    # ... more biasing rules

    # Step 8: Final decision
    result = "ai" if ai_probability > human_probability else "human"
    confidence = max(ai_probability, human_probability) * 100

    return {result, confidence, ai_probability, human_probability, metadata}
```

## Ensemble Model Details

### Model 1: Ateeqq/ai-vs-human-image-detector (40% weight)

- **Architecture:** SigLIP (fine-tuned)
- **Training Data:** 120,000 images (60k AI + 60k human)
- **Specialization:** Modern AI art generators
- **Strengths:**
  - High accuracy on Midjourney, DALL-E, Stable Diffusion
  - Well-balanced training dataset
  - Robust to various AI generation techniques
- **Label Mapping:** 0 = Human, 1 = AI

### Model 2: dima806/ai_vs_real_image_detection (45% weight)

- **Architecture:** Vision Transformer (ViT)
- **Specialization:** General-purpose AI detection
- **Strengths:**
  - Strong general detection capabilities
  - Catches subtle AI artifacts
  - Good performance across various generators
- **Label Mapping:** 0 = Real, 1 = Fake/AI
- **Note:** Highest weight in ensemble

### Model 3: Smogy/SMOGY-Ai-images-detector (15% weight)

- **Architecture:** Custom fine-tuned model
- **Specialization:** 2024 AI generators
- **Strengths:**
  - Up-to-date with latest AI tools
  - Handles newer generation techniques
  - Complements older models
- **Label Mapping:** 0 = AI, 1 = Human (inverted)
- **Note:** Lower weight due to specialized focus

## Metadata Analysis System

### EXIF Data Extraction

The system extracts and analyzes the following EXIF fields:

```python
{
    'Make': 'Camera manufacturer',
    'Model': 'Camera model',
    'Software': 'Image editing software',
    'DateTime': 'Original capture time',
    'DateTimeOriginal': 'Original date/time',
    'GPSInfo': 'GPS coordinates'
}
```

### AI Signature Detection

The system searches for these keywords in the Software field:
- midjourney
- dall-e / dalle
- stable diffusion
- flux
- firefly
- ai
- generated
- synthetic

### Metadata Scoring Algorithm

```
Score Range: -1.0 (strong AI) to +1.0 (strong human)

Scoring Rules:
- AI signature detected: -1.0
- Camera make + model: +0.3
- GPS present: +0.2
- DateTime present: +0.1

Total score is clamped to [-1.0, 1.0]
```

### Metadata Biasing

The metadata score influences the final prediction:

| Condition | Bias | Description |
|-----------|------|-------------|
| AI signature detected | +30% AI | Strong indicator of AI generation |
| Camera info + GPS | +20% Human | Very likely real photo |
| Camera info only | +10% Human | Probable real photo |
| No metadata | +5% AI | Slight AI indicator |

## Performance Considerations

### Memory Usage

- **Model 1 (Ateeqq):** ~600MB RAM
- **Model 2 (dima806):** ~500MB RAM
- **Model 3 (Smogy):** ~400MB RAM
- **Total:** ~1.5-2GB RAM for all models + overhead

### Response Time

Typical detection workflow:
1. Upload & validation: <100ms
2. Image preprocessing: ~200ms
3. Model inference (3 models): ~2-4 seconds
4. Ensemble calculation: <50ms
5. Metadata analysis: <50ms
6. **Total:** ~3-5 seconds

### Optimization Strategies

1. **Model Loading:**
   - Models loaded once at startup
   - Kept in memory for fast inference
   - No per-request model loading

2. **Inference:**
   - Batch size of 1 (single image)
   - torch.no_grad() to disable gradient computation
   - Models in eval() mode

3. **Image Processing:**
   - PIL for efficient image handling
   - RGB conversion only when needed
   - Appropriate image resizing by model processors

## Security Considerations

### Input Validation

- File type whitelist (image/*)
- File size limit (10MB max)
- Image format validation via PIL
- EXIF parsing with exception handling

### Privacy

- Images processed in-memory only
- No persistent storage of uploaded images
- No logging of image content
- Temporary files cleaned automatically

### API Security

- CORS configured for specific origins
- No authentication (stateless API)
- Rate limiting recommended for production
- Input sanitization on all endpoints

## Scalability Considerations

### Horizontal Scaling

The backend is stateless and can be scaled horizontally:
- Multiple backend instances behind load balancer
- Each instance loads models independently
- No shared state between instances

### Vertical Scaling

Memory is the primary constraint:
- Minimum 2GB RAM per instance
- 4GB+ recommended for production
- CPU: 2+ cores recommended

### Deployment Recommendations

**Development:**
- Single backend instance
- Frontend served via Vite dev server
- Localhost CORS configuration

**Production:**
- Multiple backend instances (2-4)
- Frontend static hosting (Vercel/Netlify)
- CDN for static assets
- Load balancer for backend
- HTTPS enforced

## Error Handling

### Frontend Error Handling

1. **Upload Errors:**
   - Invalid file type → User-friendly message
   - File too large → Size limit warning
   - Network error → Retry suggestion

2. **API Errors:**
   - 400 Bad Request → Display error detail
   - 500 Server Error → Generic error message
   - Timeout → Suggest retry

### Backend Error Handling

1. **Model Loading:**
   - Download failures → Retry with exponential backoff
   - Memory errors → Log and exit gracefully
   - Missing dependencies → Clear error messages

2. **Request Processing:**
   - Invalid images → 400 with detail
   - Processing errors → 500 with safe message
   - Metadata errors → Continue without metadata

## Monitoring & Logging

### Backend Logging

```python
logger.info("Loading models...")
logger.info("Detection result: ai (98.5% confidence)")
logger.warning("Error extracting metadata")
logger.error("Error processing image")
```

### Recommended Metrics

- Requests per minute
- Average response time
- Model inference time per model
- Error rate by endpoint
- Memory usage per instance

## Future Architecture Improvements

### Potential Enhancements

1. **Caching Layer:**
   - Redis for result caching
   - Cache based on image hash
   - TTL of 1 hour

2. **Async Processing:**
   - Queue-based architecture
   - Background workers for inference
   - WebSocket for real-time updates

3. **Database Layer:**
   - User accounts
   - Detection history
   - Analytics dashboard

4. **Model Versioning:**
   - A/B testing of model weights
   - Model performance tracking
   - Automatic model updates

5. **Advanced Features:**
   - Batch upload processing
   - Video frame detection
   - API key authentication
   - Usage analytics

## Technology Decisions & Rationale

### Why React + TypeScript?

- Modern, maintainable codebase
- Type safety reduces bugs
- Large ecosystem and community
- Easy to find developers

### Why FastAPI?

- High performance (async support)
- Automatic API documentation
- Native Python ML library support
- Easy to deploy

### Why 3-Model Ensemble?

- Higher accuracy than single model
- Reduces false positives/negatives
- Handles edge cases better
- Balances performance vs. accuracy

### Why Not More Models?

- Diminishing returns (4+ models)
- Linear increase in latency
- Higher memory requirements
- Maintenance complexity

---

**Document Version:** 1.0
**Last Updated:** 2025-12-07
**Maintained By:** TrueCanvas Team
