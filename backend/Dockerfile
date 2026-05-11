FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .

# Install dependencies (CPU version of PyTorch to save space in container for simple local deployment)
RUN pip install --no-cache-dir -r requirements.txt
RUN pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu

COPY . .

EXPOSE 5000

CMD ["python", "app.py"]
