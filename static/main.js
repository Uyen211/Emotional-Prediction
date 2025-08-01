function analyzeText() {
    const text = document.getElementById('text-input').value;

    fetch('/analyze', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        query: text,
      })
    })
    .then(response => response.json())
    .then(data => {
      // Hiển thị kết quả ở đây (ví dụ: ảnh biểu đồ)
      const resultDiv = document.getElementById('result');
      resultDiv.innerHTML = `<img src="data:image/png;base64,${data.image}" alt="Emotion Chart" />`;
    })
    
    .catch(error => {
      console.error('Error:', error);
    });
  }