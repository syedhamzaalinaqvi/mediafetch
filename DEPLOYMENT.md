# Vercel Deployment Guide

## Step-by-Step Deployment

### 1. Prepare Your Repository

Ensure your project has these files:
- `vercel.json` - Vercel configuration
- `requirements.txt` - Python dependencies
- `/api` folder with serverless functions
- `/public` folder with static files

### 2. Deploy via Vercel Dashboard

1. Go to [vercel.com](https://vercel.com)
2. Sign in with GitHub/GitLab/Bitbucket
3. Click "New Project"
4. Import your repository
5. Vercel will auto-detect the configuration
6. Click "Deploy"

### 3. Deploy via Vercel CLI

```bash
# Install Vercel CLI globally
npm install -g vercel

# Login to Vercel
vercel login

# Deploy (from project root)
vercel

# Deploy to production
vercel --prod
```

### 4. Environment Variables (Optional)

If you need to add environment variables:

1. Go to your project settings on Vercel
2. Navigate to "Environment Variables"
3. Add any required variables

### 5. Custom Domain (Optional)

1. Go to your project settings
2. Navigate to "Domains"
3. Add your custom domain
4. Update DNS records as instructed

## Configuration Details

### vercel.json Explanation

```json
{
  "version": 2,
  "builds": [
    {
      "src": "api/*.py",      // Build Python serverless functions
      "use": "@vercel/python"
    },
    {
      "src": "public/**",      // Build static files
      "use": "@vercel/static"
    }
  ],
  "routes": [
    {
      "src": "/api/(.*)",      // Route API requests to functions
      "dest": "/api/$1"
    },
    {
      "src": "/(.*)",          // Route everything else to static files
      "dest": "/public/$1"
    }
  ]
}
```

## Important Considerations

### Serverless Function Limits

**Hobby Plan:**
- 10-second execution timeout
- 50MB request/response size
- 100GB bandwidth/month

**Pro Plan:**
- 60-second execution timeout
- 50MB request/response size
- 1TB bandwidth/month

### Optimizations for Production

1. **For Large Videos:**
   - Consider streaming downloads instead of buffering
   - Use chunked transfer encoding
   - Implement resume capability

2. **Rate Limiting:**
   - Add rate limiting to prevent abuse
   - Implement caching for popular videos

3. **Error Handling:**
   - Add comprehensive error logging
   - Implement retry logic for failed downloads

4. **Performance:**
   - Use CDN for static assets
   - Implement request caching
   - Optimize video format selection

## Troubleshooting

### Common Issues

**Issue: Function timeout**
- Solution: Optimize video processing or upgrade to Pro plan

**Issue: Response too large**
- Solution: Use streaming instead of buffering entire video

**Issue: CORS errors**
- Solution: Ensure flask-cors is properly configured

**Issue: Module not found**
- Solution: Verify requirements.txt includes all dependencies

## Monitoring

Vercel provides built-in monitoring:
- Function logs in the dashboard
- Real-time error tracking
- Performance metrics
- Traffic analytics

## Security Best Practices

1. Never commit API keys to the repository
2. Use Vercel environment variables for secrets
3. Implement rate limiting
4. Validate all user inputs
5. Keep dependencies updated

## Support

For Vercel-specific issues, consult:
- [Vercel Documentation](https://vercel.com/docs)
- [Vercel Community](https://github.com/vercel/vercel/discussions)
- [Python Runtime Docs](https://vercel.com/docs/runtimes#official-runtimes/python)
