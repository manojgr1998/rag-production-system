# 1. Use the exact same stable Python version you have on your Mac
FROM python:3.11-slim

# 2. Tell Docker where we are working inside the container
WORKDIR /app

# 3. Copy your requirements list first (for faster caching)
COPY requirements.txt .

# 4. Install the libraries
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copy the rest of your project files into the container
COPY . .

# 6. Make the startup script executable
#RUN chmod +x start.sh

# 7. Expose the port Streamlit uses so the web can see it
#EXPOSE 8501
EXPOSE 8000

# 8. Start the app
#CMD ["./start.sh"]
# Boot up the Chainlit UI in production mode (no -w flag)
CMD ["chainlit", "run", "ui.py", "--host", "0.0.0.0", "--port", "8000", "--headless"]