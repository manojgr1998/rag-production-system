# Secure API Key Management for Gen AI Services
Hardcoding API keys in your Python script is a critical security vulnerability. 

## Integration Steps
1. Retrieve your API keys from the Pinecone Console and Groq Dashboard.
2. Locally, store these keys in a `.env` file and use the `python-dotenv` library to load them.
3. For Azure deployment, never upload the `.env` file. Instead, navigate to the Azure Portal -> App Service -> Settings -> Environment Variables.
4. Add `PINECONE_API_KEY` and `GROQ_API_KEY` directly into the Azure Application Settings. The deployed Docker container will automatically read these values at runtime.