# Deployment Guide

## Local Development

### Using Python Virtual Environment

```bash
# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your API keys

# Run the application
streamlit run app.py
```

## Docker Deployment

### Single Container (In-Memory)

```bash
# Build image
docker build -t ai-assistant .

# Run container
docker run -p 8501:8501 \
  -e OPENAI_API_KEY=your_key \
  -e LANGSMITH_API_KEY=your_key \
  -e OPENWEATHER_API_KEY=your_key \
  ai-assistant
```

### Docker Compose (With Qdrant)

```bash
# Create .env file with your API keys
cp .env.example .env

# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## Cloud Deployment

### Streamlit Cloud

1. Push code to GitHub
2. Go to https://share.streamlit.io/
3. Connect repository
4. Add secrets in Settings:
   - OPENAI_API_KEY
   - LANGSMITH_API_KEY
   - OPENWEATHER_API_KEY

### AWS EC2

```bash
# Install Docker
sudo yum update -y
sudo yum install docker -y
sudo service docker start

# Pull and run
docker pull your-registry/ai-assistant
docker run -d -p 80:8501 \
  --env-file .env \
  your-registry/ai-assistant
```

### Google Cloud Run

```bash
# Build and push
gcloud builds submit --tag gcr.io/PROJECT-ID/ai-assistant

# Deploy
gcloud run deploy ai-assistant \
  --image gcr.io/PROJECT-ID/ai-assistant \
  --platform managed \
  --set-env-vars OPENAI_API_KEY=xxx,LANGSMITH_API_KEY=xxx
```

## Production Considerations

### Environment Variables
- Never commit .env to version control
- Use secrets management (AWS Secrets Manager, GCP Secret Manager)
- Rotate API keys regularly

### Scaling
- Use load balancer for multiple instances
- Implement Redis for shared caching
- Use persistent Qdrant cluster
- Consider async processing for PDFs

### Monitoring
- Enable LangSmith tracing
- Set up CloudWatch/Stackdriver logging
- Configure alerts for errors
- Monitor API rate limits

### Security
- Enable HTTPS/TLS
- Add authentication (OAuth, JWT)
- Implement rate limiting
- Validate all inputs
- Regular security updates

### Performance
- Use CDN for static assets
- Enable response caching
- Optimize vector search parameters
- Batch embedding generation
- Connection pooling

## Health Checks

The application includes a health check endpoint:
```
http://localhost:8501/_stcore/health
```

## Backup & Recovery

### Vector Store Backup
```bash
# If using persistent Qdrant
docker exec qdrant tar -czf /backup/qdrant-backup.tar.gz /qdrant/storage
```

### Restore
```bash
docker exec qdrant tar -xzf /backup/qdrant-backup.tar.gz -C /
```

## Troubleshooting

### Port Already in Use
```bash
# Find process
lsof -i :8501

# Kill process
kill -9 <PID>
```

### Docker Issues
```bash
# Clean up
docker system prune -a

# Rebuild
docker-compose build --no-cache
```

### Memory Issues
- Increase Docker memory limit
- Use smaller embedding models
- Reduce batch sizes
- Clear vector store cache
