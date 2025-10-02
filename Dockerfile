# Use Python base image
FROM python:3.11-slim

# Install required system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    unzip \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Download and unzip the VCTK corpus dataset
RUN curl -L -o vctk-corpus.zip https://www.kaggle.com/api/v1/datasets/download/pratt3000/vctk-corpus && \
    unzip vctk-corpus.zip -d /app/data && \
    rm vctk-corpus.zip

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy scripts
COPY resample.py .

COPY check_audios.py .

# Create output directory
RUN mkdir -p /app/output

# Run the Python script with arguments
CMD ["python", "check_audios.py", \
     "--input_dir", "/app/data", \
     "--output_dir", "/app/output", \
     "--n_jobs", "4"]