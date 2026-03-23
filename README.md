# SkinSense AI

SkinSense AI is a web-based skin analysis tool that classifies skin type (Oily, Dry, Normal, Combination) and provides personalized skincare routines, tips, and product recommendations.

## Features
- Upload or take a live photo for analysis
- Confidence scores for skin type predictions
- Personalized morning & night routines
- Do's & Don'ts for skin care
- Recommended products
- History of past analyses
- Download analysis report



## Setup & Installation

1. Clone the repository:
```bash
git clone https://github.com/<username>/skinsense-ai.git
cd skinsense-ai

2.Create a Python virtual environment
python -m venv venv

3.Activate the virtual enviroment
source venv/bin/activate      # Linux/Mac
venv\Scripts\activate         # Windows

4.Install required packages
pip install -r requirements.txt

5.Train model
python train_model.py

6.Run the app
python app.py
