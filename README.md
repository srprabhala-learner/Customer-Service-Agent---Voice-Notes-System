# Customer Service Agent - Voice Notes System

An intelligent customer service application that allows agents to manage orders and add voice notes with automatic multilingual transcription and translation.

## 🎯 Features

- **Order Management**: Create and manage customer orders in a tabular format
- **Voice Notes**: Add voice notes to each order with automatic transcription
- **Multilingual Support**: Automatically detect language from voice/text and transcribe accordingly
- **Translation**: Translate notes to English for cross-team understanding
- **Note History**: View complete history of all notes for each order
- **Flexible AI Models**: Choose between HuggingFace Cloud or Ollama Local for translation

## 📋 Requirements

- Python 3.8+
- SQLite (included with Python)
- Internet connection (for HuggingFace models and Google Speech Recognition)
- Optional: Ollama installed locally (for local translation)

## 🚀 Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Environment Variables

Create a `.env` file in the project root:

```env
# Optional: For HuggingFace translation
HUGGINGFACE_API_TOKEN=your_huggingface_token_here
```

**Note**: HuggingFace API token is optional. The app will work without it, but translation may be limited.

### 3. Install System Dependencies (for audio processing)

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get update
sudo apt-get install portaudio19-dev python3-pyaudio ffmpeg
```

**macOS:**
```bash
brew install portaudio ffmpeg
```

**Windows:**
- Install [FFmpeg](https://ffmpeg.org/download.html) and add to PATH
- PyAudio wheels are usually available via pip

### 4. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser at `http://localhost:8501`

## 📖 Usage

### Creating Orders

1. Use the sidebar to create a new order
2. Enter an Order ID (required) and optional Summary
3. Click "Create Order"

### Adding Voice Notes

1. Click the "📝 Notes" button for any order
2. Upload an audio file (WAV, MP3, M4A, OGG, FLAC)
3. The system will:
   - Transcribe the audio to text
   - Detect the language automatically
   - Translate to English (if not already in English)
4. Review the transcription and translation
5. Click "💾 Save Note" to save

### Viewing Note History

1. Click "📝 Notes" on any order
2. Expand any note in the history section to view:
   - Original text in the detected language
   - English translation
   - Creation timestamp

### Model Selection

In the sidebar, choose your preferred translation model:
- **HuggingFace Cloud**: Fast cloud-based models (requires internet)
- **Ollama Local**: Local models (private, requires Ollama installed)

## 🏗️ Architecture

### Database Schema

**Orders Table:**
- `order_id` (TEXT, PRIMARY KEY)
- `created_date` (TEXT)
- `modified_date` (TEXT)
- `summary` (TEXT)

**Notes Table:**
- `note_id` (INTEGER, PRIMARY KEY, AUTOINCREMENT)
- `order_id` (TEXT, FOREIGN KEY)
- `created_date` (TEXT)
- `original_text` (TEXT)
- `original_language` (TEXT)
- `translated_text` (TEXT)
- `audio_file_path` (TEXT)

### Module Structure

- **`app.py`**: Main Streamlit application
- **`database.py`**: SQLite database operations
- **`voice_processor.py`**: Speech-to-text and language detection
- **`translator.py`**: Translation using HuggingFace or Ollama

## 🔧 Technical Details

### Speech Recognition
- Uses Google Speech Recognition API (free, requires internet)
- Supports multiple languages: English, Spanish, French, German, Hindi, Chinese, Japanese, and more
- Automatic language detection from audio

### Language Detection
- Uses `langdetect` library for text-based language detection
- More accurate than audio-based detection for transcribed text

### Translation
- **HuggingFace**: Uses T5-based models (flan-t5-base, flan-t5-large)
- **Ollama**: Supports Mistral, Llama 3.1, and Gemma models
- Automatic fallback if primary provider fails

### Audio Processing
- Supports multiple formats: WAV, MP3, M4A, OGG, FLAC
- Automatic conversion to WAV for speech recognition
- Audio files stored in `data/audio/` directory

## 📝 Supported Languages

The system supports transcription and translation for:
- English (en)
- Spanish (es)
- French (fr)
- German (de)
- Hindi (hi)
- Chinese (zh)
- Japanese (ja)
- Portuguese (pt)
- Russian (ru)
- Arabic (ar)
- Italian (it)
- Korean (ko)

## 🐛 Troubleshooting

### Audio Transcription Fails
- Ensure audio file is clear and not corrupted
- Check internet connection (Google Speech Recognition requires internet)
- Try a different audio format (WAV recommended)

### Translation Not Working
- For HuggingFace: Check if `HUGGINGFACE_API_TOKEN` is set in `.env`
- For Ollama: Ensure Ollama is installed and running (`ollama serve`)
- Check model availability: `ollama list`

### PyAudio Installation Issues
- Linux: Install `portaudio19-dev` first
- macOS: Install via Homebrew
- Windows: Use pre-built wheels from PyPI

## 📄 License

This project is for educational and learning purposes.

## 🤝 Contributing

This is a learning project. Feel free to fork and modify for your own use.

## 📚 Dependencies

- `streamlit`: Web application framework
- `python-dotenv`: Environment variable management
- `huggingface_hub`: HuggingFace Inference API
- `langchain-ollama`: Ollama integration
- `SpeechRecognition`: Speech-to-text conversion
- `langdetect`: Language detection from text
- `pydub`: Audio processing
- `pyaudio`: Audio I/O (optional, for microphone input)

---

**Built with ❤️ for efficient customer service management**

