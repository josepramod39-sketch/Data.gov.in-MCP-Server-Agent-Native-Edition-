FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source
COPY src/ ./src/
COPY pyproject.toml .

# Install package
RUN pip install --no-cache-dir -e .

# Environment
ENV DATAGOVINDIA_API_KEY=""

# Expose port for HTTP modes
EXPOSE 8000

# Default: stdio mode
CMD ["datagovindia-mcp"]
