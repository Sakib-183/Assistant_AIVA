# AIVA – Your Personal Voice Assistant 🎤🤖

AIVA is a simple yet powerful Python-based personal voice assistant that can listen to voice commands, open apps, browse websites, play YouTube videos, chat casually, tell jokes, and even use Gemini AI for smart responses.

This is an early version of the project and will be improved over time with more advanced features.

---

## ✨ Features

### 🔊 **Voice Recognition**
- Recognizes English and Bangla voice commands.
- Automatic language detection.

### 🗣️ **Text-to-Speech**
- Multilingual TTS using gTTS.
- Offline fallback using pyttsx3.

### 🌐 **Web Functions**
- Open popular websites (YouTube, Facebook, Google, etc.)
- Open any website by URL.
- Play YouTube videos directly.

### 💻 **System Control**
- Open installed software.
- Close running applications.
- Close File Explorer safely.

### ⏰ **Utility Tools**
- Tells current date & time.
- Basic casual conversation.
- Tells jokes.
- Smart responses using Google Gemini API.

---

## 🛠️ Technologies Used

- Python 3
- SpeechRecognition  
- gTTS + pygame  
- pyttsx3  
- pywhatkit  
- pywinauto  
- AppOpener  
- Google Gemini API  
- dotenv  

---

## 📦 Installation

Clone the repository:

https://github.com/Sakib-183/Assistant_AIVA.git


Install requirements:

pip install -r requirements.txt


Add your Gemini API key in `key.env`:

GEN_API_KEY=your_key_here

Run the assistant:

python aiva.py

---

## 📁 Project Structure

AIVA/
│── aiva.py
│── key.env
│── requirements.txt
│── README.md
│── .gitignore

---

## 🚀 Future Improvements
- Hotword detection ("Hey Aiva")
- GUI interface
- Conversation memory
- Media control (volume, brightness)
- Smart notifications

---

## 🤝 Contributing
Pull requests are welcome! Feel free to improve the assistant or add new features.

---

## 📄 License
This project is licensed under the MIT License.

