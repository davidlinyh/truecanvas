from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from transformers import AutoImageProcessor, AutoModelForImageClassification
from PIL import Image
from PIL.ExifTags import TAGS
import torch
import io
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(title="TrueCanvas API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global model variables
model = None
processor = None
MODEL_NAME = "Ateeqq/ai-vs-human-image-detector"

# Secondary model for ensemble detection
model2 = None
processor2 = None
MODEL_NAME2 = "dima806/ai_vs_real_image_detection"

# Third model for ensemble detection
model3 = None
processor3 = None
MODEL_NAME3 = "Smogy/SMOGY-Ai-images-detector"

@app.on_event("startup")
async def load_model():
    """Load all 3 AI detection models on startup"""
    global model, processor, model2, processor2, model3, processor3
    try:
        logger.info(f"Loading model 1/3: {MODEL_NAME} (Modern AI Art)")
        processor = AutoImageProcessor.from_pretrained(MODEL_NAME)
        model = AutoModelForImageClassification.from_pretrained(MODEL_NAME)
        model.eval()
        logger.info("✓ Model 1/3 loaded!")

        logger.info(f"Loading model 2/3: {MODEL_NAME2} (ViT AI Detection)")
        processor2 = AutoImageProcessor.from_pretrained(MODEL_NAME2)
        model2 = AutoModelForImageClassification.from_pretrained(MODEL_NAME2)
        model2.eval()
        logger.info("✓ Model 2/3 loaded!")

        logger.info(f"Loading model 3/3: {MODEL_NAME3} (2024 AI Generators)")
        processor3 = AutoImageProcessor.from_pretrained(MODEL_NAME3)
        model3 = AutoModelForImageClassification.from_pretrained(MODEL_NAME3)
        model3.eval()
        logger.info("✓ Model 3/3 loaded!")

        logger.info("🎉 All 3 models loaded successfully! Ensemble ready.")
    except Exception as e:
        logger.error(f"Error loading models: {str(e)}")
        raise

def extract_metadata_indicators(pil_image):
    """Extract EXIF metadata and analyze for AI/human indicators"""
    try:
        exif_data = pil_image._getexif()

        if not exif_data:
            return {
                "has_metadata": False,
                "has_camera_info": False,
                "has_gps": False,
                "software": None,
                "ai_signature_detected": False,
                "metadata_score": 0.0  # No metadata = slight AI indicator
            }

        # Extract relevant fields
        exif = {TAGS.get(tag, tag): value for tag, value in exif_data.items()}

        has_camera_make = 'Make' in exif
        has_camera_model = 'Model' in exif
        has_gps = 'GPSInfo' in exif
        software = exif.get('Software', '')

        # Check for AI software signatures
        ai_signatures = ['midjourney', 'dall-e', 'dalle', 'stable diffusion',
                        'flux', 'firefly', 'ai', 'generated', 'synthetic']
        ai_signature_detected = any(sig in str(software).lower() for sig in ai_signatures)

        # Calculate metadata score (-1.0 to +1.0)
        # Positive = human indicator, Negative = AI indicator
        score = 0.0

        if ai_signature_detected:
            score -= 1.0  # Strong AI indicator
        elif has_camera_make and has_camera_model:
            score += 0.3  # Camera info suggests human

        if has_gps:
            score += 0.2  # GPS suggests real photo

        if 'DateTime' in exif or 'DateTimeOriginal' in exif:
            score += 0.1  # Timestamp present

        return {
            "has_metadata": True,
            "has_camera_info": has_camera_make or has_camera_model,
            "camera_make": exif.get('Make', None),
            "camera_model": exif.get('Model', None),
            "has_gps": has_gps,
            "software": software if software else None,
            "ai_signature_detected": ai_signature_detected,
            "metadata_score": score
        }
    except Exception as e:
        logger.warning(f"Error extracting metadata: {str(e)}")
        return {
            "has_metadata": False,
            "has_camera_info": False,
            "has_gps": False,
            "software": None,
            "ai_signature_detected": False,
            "metadata_score": 0.0
        }

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "online",
        "model": MODEL_NAME,
        "version": "1.0.0"
    }

@app.post("/api/detect")
async def detect_image(image: UploadFile = File(...)):
    """
    Detect if an uploaded image is AI-generated or human-created
    
    Returns:
        - result: 'ai' or 'human'
        - confidence: confidence percentage for the prediction
        - aiProbability: probability that image is AI-generated
        - humanProbability: probability that image is human-created
        - likelySource: likely AI generator if AI-generated
    """
    try:
        # Validate file type
        if not image.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        # Read image file
        contents = await image.read()
        
        # Convert to PIL Image
        try:
            # Open image but don't convert yet (preserve EXIF)
            pil_image_original = Image.open(io.BytesIO(contents))
            # Extract metadata from original
            metadata = extract_metadata_indicators(pil_image_original)
            # Now convert to RGB for model processing
            pil_image = pil_image_original.convert("RGB")
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Invalid image file: {str(e)}")
        
        # Process image with all 3 models
        inputs1 = processor(images=pil_image, return_tensors="pt")
        inputs2 = processor2(images=pil_image, return_tensors="pt")
        inputs3 = processor3(images=pil_image, return_tensors="pt")

        # Run inference on all 3 models
        with torch.no_grad():
            # Model 1: Ateeqq (Label 0: Human, Label 1: AI)
            outputs1 = model(**inputs1)
            predictions1 = outputs1.logits.softmax(dim=-1)
            human_prob1 = predictions1[0][0].item()
            ai_prob1 = predictions1[0][1].item()

            # Model 2: dima806 (Label 0: REAL, Label 1: FAKE/AI)
            outputs2 = model2(**inputs2)
            predictions2 = outputs2.logits.softmax(dim=-1)
            human_prob2 = predictions2[0][0].item()
            ai_prob2 = predictions2[0][1].item()

            # Model 3: Smogy (Label 0: ai, Label 1: human)
            # Note: This model has inverted labels
            outputs3 = model3(**inputs3)
            predictions3 = outputs3.logits.softmax(dim=-1)
            human_prob3 = predictions3[0][1].item()  # human
            ai_prob3 = predictions3[0][0].item()     # ai

        # Hybrid ensemble: Combine accuracy-based weights with confidence
        # Base weights redistributed after removing deepfake model (was 0.35, 0.40, 0.10, 0.15)
        base_weights = [0.40, 0.45, 0.15]  # [Ateeqq, dima806, Smogy]

        # Confidence scores (max probability from each model)
        confidences = [
            max(human_prob1, ai_prob1),
            max(human_prob2, ai_prob2),
            max(human_prob3, ai_prob3)
        ]

        # Calculate final weights: base_weight * confidence
        final_weights = [base_weights[i] * confidences[i] for i in range(3)]
        total_weight = sum(final_weights)
        normalized_weights = [w / total_weight for w in final_weights]

        # Calculate weighted ensemble probabilities
        human_probs = [human_prob1, human_prob2, human_prob3]
        ai_probs = [ai_prob1, ai_prob2, ai_prob3]

        human_prob = sum(normalized_weights[i] * human_probs[i] for i in range(3))
        ai_prob = sum(normalized_weights[i] * ai_probs[i] for i in range(3))

        # Strong metadata signal biasing
        if metadata['ai_signature_detected']:
            # AI signature found in metadata - heavily bias toward AI
            logger.info("AI signature detected in metadata - strong AI bias")
            ai_prob = min(1.0, ai_prob + 0.30)
            human_prob = max(0.0, human_prob - 0.30)
        elif metadata['has_camera_info'] and metadata['has_gps']:
            # Camera info + GPS - heavily bias toward human
            logger.info("Camera info and GPS detected - strong human bias")
            human_prob = min(1.0, human_prob + 0.20)
            ai_prob = max(0.0, ai_prob - 0.20)
        elif metadata['has_camera_info']:
            # Just camera info - moderate human bias
            logger.info("Camera info detected - moderate human bias")
            human_prob = min(1.0, human_prob + 0.10)
            ai_prob = max(0.0, ai_prob - 0.10)
        elif not metadata['has_metadata']:
            # No metadata at all - slight AI indicator (many AI images lack metadata)
            logger.info("No metadata detected - slight AI bias")
            ai_prob = min(1.0, ai_prob + 0.05)
            human_prob = max(0.0, human_prob - 0.05)

        # Determine result based on ensemble
        is_ai = ai_prob > human_prob
        confidence = max(ai_prob, human_prob) * 100

        # Cap confidence at 99% (never 100% certain)
        confidence = min(99.0, confidence)

        # Determine likely source if AI
        likely_source = None
        if is_ai:
            if metadata['ai_signature_detected'] and metadata['software']:
                likely_source = f"Detected in metadata: {metadata['software']}"
            else:
                likely_source = "Midjourney, DALL-E, Stable Diffusion, Flux, or similar AI generator"

        result = {
            "result": "ai" if is_ai else "human",
            "confidence": round(confidence, 2),
            "aiProbability": round(ai_prob * 100, 2),
            "humanProbability": round(human_prob * 100, 2),
            "likelySource": likely_source,
            "metadata": {
                "hasMetadata": metadata['has_metadata'],
                "hasCameraInfo": metadata['has_camera_info'],
                "cameraInfo": f"{metadata.get('camera_make', '')} {metadata.get('camera_model', '')}".strip() if metadata.get('camera_make') or metadata.get('camera_model') else None,
                "hasGPS": metadata['has_gps'],
                "aiSignatureDetected": metadata['ai_signature_detected'],
                "metadataScore": round(metadata['metadata_score'], 2)
            }
        }
        
        logger.info(f"Detection result: {result['result']} ({result['confidence']}% confidence)")
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing image: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing image: {str(e)}")

@app.get("/api/health")
async def health_check():
    """Check if all models are loaded and ready"""
    if (model is None or processor is None or
        model2 is None or processor2 is None or
        model3 is None or processor3 is None):
        raise HTTPException(status_code=503, detail="Models not loaded")
    return {
        "status": "healthy",
        "models_loaded": True,
        "ensemble": "3 models",
        "models": [MODEL_NAME, MODEL_NAME2, MODEL_NAME3]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
