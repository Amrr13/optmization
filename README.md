# NeuralGen AutoML Platform

NeuralGen is a complete AutoML platform that automatically discovers the optimal neural network architectures for specific datasets using a Genetic Algorithm (GA).

## Features
- **Backend:** Flask and PyTorch. Uses GA to evolve architectures (layers, channels, kernel sizes, dropouts).
- **Frontend:** React + Vite. Highly interactive, premium glassmorphic UI. Visualizes real-time evolution, fitness metrics, and displays top architectures.
- **Local Deployment:** Fully dockerized for seamless setup.

## Prerequisites
- Docker and Docker Compose installed.
- (Alternative) Python 3.10+ and Node.js 18+ for manual local setup.

## Quick Start (Docker)

1. Clone or navigate to this repository.
2. Run Docker Compose:
   ```bash
   docker-compose up --build
   ```
3. Open your browser and navigate to `http://localhost`.

## Manual Setup (Without Docker)

### Backend
1. Open a terminal and navigate to the `backend/` folder.
2. (Optional) Create a virtual environment: `python -m venv venv` and activate it.
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the Flask server:
   ```bash
   python app.py
   ```
   The backend will run on `http://localhost:5000`.

### Frontend
1. Open a new terminal and navigate to the `frontend/` folder.
2. Install dependencies:
   ```bash
   npm install
   ```
3. Run the development server:
   ```bash
   npm run dev
   ```
4. Open the displayed local URL (usually `http://localhost:5173`).

## Usage Instructions

1. **Upload Dataset:** Package your image dataset into a `.zip` file. Inside the zip, images should be organized in subfolders representing their classes (e.g., `dataset/dogs/1.jpg`, `dataset/cats/1.jpg`).
2. Drag and drop the `.zip` file into the upload zone.
3. **Start Evolution:** Once uploaded, click "Start Evolution" on the dashboard.
4. **Monitor:** Watch the real-time Recharts graph as the Genetic Algorithm evolves models across generations.
5. **Results:** View the best discovered architectures, their specific hyperparameters, and their accuracy at the bottom of the page.

## Evolutionary Process
- **Genes:** Defines the number of convolution layers, base channels, kernel size, fully connected layers, dropout rate, and learning rate.
- **Population:** Evaluates multiple random networks, training them for a few epochs.
- **Selection:** Keeps top performers and uses tournament selection to breed the rest.
- **Crossover & Mutation:** Combines genes of parents and randomly mutates them to explore new architectures.
