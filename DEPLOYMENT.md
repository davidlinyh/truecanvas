# Deployment Guide for TrueCanvas

Complete guide for deploying your AI image detector to production.

## Table of Contents
1. [Frontend Deployment](#frontend-deployment)
2. [Backend Deployment](#backend-deployment)
3. [Environment Variables](#environment-variables)
4. [Cost Estimates](#cost-estimates)
5. [Domain Setup](#domain-setup)

---

## Frontend Deployment

### Option 1: Vercel (Recommended - FREE)

**Steps:**

1. **Prepare for deployment**
   ```bash
   cd frontend
   npm run build
   ```

2. **Deploy to Vercel**
   - Go to [vercel.com](https://vercel.com)
   - Sign up/login with GitHub
   - Click "New Project"
   - Import your GitHub repository
   - Framework: Vite
   - Root Directory: `frontend`
   - Build Command: `npm run build`
   - Output Directory: `dist`
   - Click "Deploy"

3. **Configure environment**
   - Add environment variable: `VITE_API_URL=https://your-backend-url.com`
   - Update `App.tsx` to use `import.meta.env.VITE_API_URL` instead of `http://localhost:8000`

4. **Done!** Your frontend is live at `https://your-project.vercel.app`

**Cost:** FREE for hobby projects

---

### Option 2: Netlify (Also FREE)

1. **Build your project**
   ```bash
   cd frontend
   npm run build
   ```

2. **Deploy to Netlify**
   - Go to [netlify.com](https://netlify.com)
   - Drag and drop the `dist` folder
   - Or connect GitHub for continuous deployment

**Cost:** FREE for personal projects

---

## Backend Deployment

### Option 1: Render (Recommended)

**Steps:**

1. **Prepare your repository**
   - Push code to GitHub
   - Make sure `requirements.txt` is in `backend/` folder

2. **Deploy to Render**
   - Go to [render.com](https://render.com)
   - Sign up/login
   - Click "New +" → "Web Service"
   - Connect your GitHub repository
   - Configure:
     - Name: `truecanvas-api`
     - Root Directory: `backend`
     - Runtime: Python 3
     - Build Command: `pip install -r requirements.txt`
     - Start Command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
     - Instance Type: "Starter" ($7/month) or "Standard" ($25/month)

3. **Environment Variables** (if needed)
   - `PYTHON_VERSION=3.10`
   - `MODEL_CACHE_DIR=/opt/render/.cache`

4. **Wait for deployment** (~5-10 minutes for first deploy)
   - Model will download automatically on first start
   - Check logs for progress

5. **Get your API URL**: `https://your-service.onrender.com`

**Cost:** $7-25/month depending on plan

**Pros:**
- Easy setup
- Auto-scaling
- Free SSL
- Automatic deploys from GitHub

**Cons:**
- Cold starts (free tier spins down after inactivity)
- Need paid plan for production

---

### Option 2: Railway

1. **Deploy to Railway**
   - Go to [railway.app](https://railway.app)
   - Sign up with GitHub
   - Click "New Project" → "Deploy from GitHub repo"
   - Select your repository
   - Railway auto-detects Python
   - Set root directory: `backend`
   - Add start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`

2. **Configure**
   - Minimum 2GB RAM recommended
   - Environment variables if needed

**Cost:** $5-20/month (pay as you go)

---

### Option 3: Fly.io

1. **Install Fly CLI**
   ```bash
   curl -L https://fly.io/install.sh | sh
   ```

2. **Create Dockerfile** (in backend folder):
   ```dockerfile
   FROM python:3.10-slim

   WORKDIR /app

   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt

   COPY . .

   EXPOSE 8000

   CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
   ```

3. **Deploy**
   ```bash
   cd backend
   fly launch
   fly deploy
   ```

**Cost:** ~$5-10/month

---

## Environment Variables

### Frontend Environment Variables

Create `.env.production` in `frontend/`:

```env
VITE_API_URL=https://your-backend-api.com
```

Update `App.tsx`:
```typescript
const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

// Then use it in fetch:
const response = await fetch(`${API_URL}/api/detect`, {
  method: 'POST',
  body: formData,
});
```

### Backend Environment Variables

Optional `.env` in `backend/`:

```env
# If needed for specific configurations
MODEL_CACHE_DIR=/path/to/cache
LOG_LEVEL=INFO
ALLOWED_ORIGINS=https://your-frontend.vercel.app
```

---

## Cost Estimates

### Budget Deployment (~$7-12/month)

**Frontend:** Vercel/Netlify FREE  
**Backend:** Render Starter ($7/month)  
**Domain:** Namecheap ($12/year = $1/month)  
**Total:** ~$8/month

**Suitable for:**
- MVP/beta testing
- Low traffic (< 1000 users/month)
- Portfolio project

---

### Production Deployment (~$50-100/month)

**Frontend:** Vercel Pro ($20/month) or Netlify Pro ($19/month)  
**Backend:** Render Standard ($25/month) + 2GB RAM ($10/month)  
**Domain:** Premium domain ($50-200/year)  
**CDN:** Cloudflare FREE  
**Monitoring:** Sentry ($26/month)  
**Total:** ~$75-100/month

**Suitable for:**
- Production app
- 10,000-50,000 users/month
- Professional business

---

### Enterprise Deployment ($500+/month)

**Frontend:** Vercel Enterprise (custom)  
**Backend:** Dedicated server or AWS ECS ($200-500/month)  
**Database:** PostgreSQL hosted ($50-100/month)  
**Monitoring:** DataDog ($100+/month)  
**Support:** 24/7 monitoring  
**Total:** $500-1000+/month

---

## Domain Setup

### 1. Buy a Domain

**Budget options:**
- Namecheap: $8-12/year
- Google Domains: $12-20/year
- Porkbun: $8-15/year

**Recommended domains:**
- truecanvas.ai ($15-30/year)
- artauthent.com ($12/year)
- detectai.art ($25/year)

### 2. Configure DNS

**For Vercel:**
1. Go to your Vercel project
2. Settings → Domains
3. Add your domain
4. Follow DNS instructions
5. Update nameservers at your domain registrar

**For Render:**
1. Go to your Render service
2. Settings → Custom Domain
3. Add your domain
4. Create CNAME record: `api.yourdomain.com` → `your-service.onrender.com`

### 3. SSL Certificate

Both Vercel and Render provide **FREE automatic SSL** (Let's Encrypt).

---

## Production Checklist

Before going live:

### Frontend
- [ ] Update API URL to production
- [ ] Enable production build optimization
- [ ] Add Google Analytics (optional)
- [ ] Test on multiple devices
- [ ] Add meta tags for SEO
- [ ] Set up error monitoring (Sentry)

### Backend
- [ ] Set CORS origins to production domain
- [ ] Enable rate limiting
- [ ] Set up logging
- [ ] Configure proper error messages
- [ ] Test with production traffic
- [ ] Set up health check monitoring
- [ ] Add API authentication (if needed)

### Both
- [ ] Set up monitoring alerts
- [ ] Create backup plan
- [ ] Document deployment process
- [ ] Set up CI/CD pipeline
- [ ] Test payment integration (if applicable)
- [ ] Prepare Terms of Service
- [ ] Prepare Privacy Policy

---

## Monitoring & Maintenance

### Uptime Monitoring (FREE)
- UptimeRobot: https://uptimerobot.com
- Ping every 5 minutes
- Email/SMS alerts on downtime

### Error Tracking
- Sentry: https://sentry.io (FREE for small projects)
- LogRocket: https://logrocket.com (session replay)

### Analytics
- Google Analytics 4 (FREE)
- Mixpanel (FREE for <100k users)
- Plausible Analytics ($9/month, privacy-focused)

---

## Scaling Considerations

### When to Upgrade Backend

**Upgrade from Starter to Standard when:**
- > 5,000 detections/month
- Response time > 5 seconds
- Memory usage > 80%
- Multiple concurrent users

**Consider dedicated GPU when:**
- > 50,000 detections/month
- Need < 2 second response time
- Batch processing required

**GPU Options:**
- AWS EC2 g4dn.xlarge: ~$500/month
- Google Cloud GPU: ~$400-600/month
- Lambda GPU: Pay per use

---

## Troubleshooting Deployment

### Frontend Issues

**Problem:** Blank page after deployment
- **Solution:** Check console for errors, ensure API_URL is correct

**Problem:** 404 on routes
- **Solution:** Configure SPA routing in Vercel/Netlify settings

### Backend Issues

**Problem:** Model download timeout
- **Solution:** Increase deployment timeout, or pre-download model in Dockerfile

**Problem:** Out of memory
- **Solution:** Upgrade to 2GB+ RAM plan

**Problem:** Slow cold starts
- **Solution:** Keep service warm with cron job or upgrade plan

---

## Support

**Deployment help:**
- Render docs: https://render.com/docs
- Vercel docs: https://vercel.com/docs
- Railway docs: https://docs.railway.app

**Model issues:**
- Hugging Face forums: https://discuss.huggingface.co

---

**Good luck with your deployment! 🚀**

Remember: Start small, validate, then scale based on demand.
