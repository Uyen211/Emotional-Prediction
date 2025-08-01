import os
import re
import io
import base64
import pickle
import traceback

# --- Matplotlib backend fix ---
import matplotlib
matplotlib.use('Agg')  # Dùng backend không cần GUI
import matplotlib.pyplot as plt

# --- NLP & ML ---
import nltk
import numpy as np
from nltk.corpus import stopwords
from keras.preprocessing.sequence import pad_sequences
from tensorflow.keras.models import load_model

# --- Flask ---
from flask import Flask, render_template, request, jsonify

# --- INIT ---
app = Flask(__name__)
nltk.download('stopwords')
stop_words = set(stopwords.words('english'))

# --- LOAD MODEL & TOKENIZER ---
model = load_model("emotion_model (1).h5")
with open("tokenizer.pkl", "rb") as f:
    tokenizer = pickle.load(f)

MAXLEN = 79

# --- Emotion labels ---
label_map = {
    0: "Sadness",
    1: "Joy",
    2: "Love",
    3: "Anger",
    4: "Fear",
    5: "Surprise"
}

# --- TEXT PREPROCESSING ---
def preprocess_text(text):
    text = re.sub(r"http\S+", "", text)
    text = re.sub(r'[^\w\s]', '', text)
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'\d+', '', text)
    text = text.lower()
    text = ' '.join(word for word in text.split() if word not in stop_words)
    return text

# --- ROUTES ---
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        data = request.get_json()
        query = data.get("query", "").strip()

        if not query:
            return jsonify({"error": "Query is empty"}), 400

        # --- Prediction ---
        cleaned = preprocess_text(query)
        sequences = tokenizer.texts_to_sequences([cleaned])
        padded = pad_sequences(sequences, maxlen=MAXLEN, padding='post')
        
        # --- Predict ---
        preds = model.predict(padded)[0]
        # Lấy nhãn và xác suất
        labels = [label_map[i] for i in range(len(preds))]
        probs = preds.tolist()

        # Màu riêng cho từng nhãn
        colors = ['#FFD580', '#A1C9F1', '#E6A8D7', '#FF9999', '#B5EAD7', '#FFDAC1']

        # Vẽ biểu đồ
        plt.figure(figsize=(8, 5))
        bars = plt.bar(labels, probs, color=colors)  # Mỗi nhãn một màu
        plt.title('Emotion Prediction')
        plt.xlabel('Emotion')
        plt.ylabel('Probability')

        # In giá trị trên đầu mỗi cột
        for bar in bars:
            yval = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2, yval + 0.01, f'{yval:.2f}', ha='center', fontsize=10)

        plt.ylim(0, 1)
        plt.tight_layout()

        # Chuyển sang base64 để gửi về frontend
        buf = io.BytesIO()
        plt.savefig(buf, format="png")
        buf.seek(0)
        img_base64 = base64.b64encode(buf.read()).decode("utf-8")
        plt.close()

        return jsonify({"image": img_base64})


    except Exception as e:
        print("[ERROR]", traceback.format_exc())
        return jsonify({"error": f"Server error: {str(e)}"}), 500

# --- RUN ---
if __name__ == '__main__':
    app.run(debug=True)
