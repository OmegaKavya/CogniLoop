FROM python:3.12-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Expose port
EXPOSE 5001

# Set environment variables
ENV FLASK_APP=app.py
ENV FLASK_ENV=production
# Write log lines out at once. Without this Python holds print() output in
# a buffer when it is not writing to a terminal, so the app's own lines
# ([QuizGen], [LLM]) did not reach Render's log as they happened.
ENV PYTHONUNBUFFERED=1

# Run the application with a production WSGI server.
# Render (and most PaaS hosts) inject $PORT; default to 5001 for local `docker run`.
# Single worker: this app can load a PyTorch-based embedding model (RAG_ENABLED=true),
# and each worker would load its own copy -- 1 worker avoids doubling memory use on
# memory-constrained hosts. Override with WEB_CONCURRENCY on hosts with more headroom.
# Threads within that worker share its memory, so they cost no extra model copy;
# they let one slow request (a model call, say) run without holding up everyone
# else. Override with WEB_THREADS.
CMD gunicorn --bind 0.0.0.0:${PORT:-5001} --workers ${WEB_CONCURRENCY:-1} --threads ${WEB_THREADS:-4} --timeout 120 app:app
