"""
Voice processing module for speech-to-text and language detection.
"""
import streamlit as st
import os
import io
import wave
from pathlib import Path
from typing import Tuple, Optional
from datetime import datetime

# Speech recognition
try:
    import speech_recognition as sr
    SPEECH_RECOGNITION_AVAILABLE = True
except ImportError:
    SPEECH_RECOGNITION_AVAILABLE = False
    sr = None

# Language detection
try:
    from langdetect import detect, LangDetectException
    LANGDETECT_AVAILABLE = True
except ImportError:
    LANGDETECT_AVAILABLE = False

# Audio processing
try:
    import pydub
    from pydub import AudioSegment
    PYDUB_AVAILABLE = True
except ImportError:
    PYDUB_AVAILABLE = False
    AudioSegment = None

# Real-time audio recording
try:
    import pyaudio
    PYAUDIO_AVAILABLE = True
except ImportError:
    PYAUDIO_AVAILABLE = False
    pyaudio = None

AUDIO_DIR = Path("data/audio")
AUDIO_DIR.mkdir(parents=True, exist_ok=True)

def save_uploaded_audio(uploaded_file, order_id: str) -> str:
    """Save uploaded audio file and return path."""
    file_extension = uploaded_file.name.split('.')[-1]
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{order_id}_{timestamp}.{file_extension}"
    filepath = AUDIO_DIR / filename
    
    with open(filepath, "wb") as f:
        f.write(uploaded_file.getbuffer())
    
    return str(filepath)

def convert_audio_to_wav(audio_path: str) -> str:
    """Convert audio file to WAV format for speech recognition."""
    if not PYDUB_AVAILABLE:
        return audio_path  # Return original if pydub not available
    
    try:
        audio = AudioSegment.from_file(audio_path)
        wav_path = audio_path.rsplit('.', 1)[0] + '.wav'
        audio.export(wav_path, format="wav")
        return wav_path
    except Exception as e:
        print(f"Audio conversion error: {e}")
        return audio_path

def speech_to_text(audio_file_path: str, language: str = None) -> Tuple[Optional[str], str]:
    """
    Convert speech to text using Google Speech Recognition.
    
    Returns:
        Tuple of (transcribed_text, detected_language)
    """
    if not SPEECH_RECOGNITION_AVAILABLE:
        return None, "en"
    
    try:
        recognizer = sr.Recognizer()
        
        # Convert to WAV if needed
        wav_path = convert_audio_to_wav(audio_file_path)
        
        with sr.AudioFile(wav_path) as source:
            # Adjust for ambient noise
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            audio_data = recognizer.record(source)
        
        # Try with specified language first, then auto-detect
        try:
            if language:
                text = recognizer.recognize_google(audio_data, language=language)
                detected_lang = language.split('-')[0]  # Extract language code
            else:
                # Try multiple languages
                languages_to_try = ['en-US', 'es-ES', 'fr-FR', 'de-DE', 'hi-IN', 'zh-CN', 'ja-JP']
                text = None
                detected_lang = 'en'
                
                for lang in languages_to_try:
                    try:
                        text = recognizer.recognize_google(audio_data, language=lang)
                        detected_lang = lang.split('-')[0]
                        break
                    except sr.UnknownValueError:
                        continue
                
                if not text:
                    # Last resort: try without language specification
                    text = recognizer.recognize_google(audio_data)
                    detected_lang = 'en'
            
            return text, detected_lang
            
        except sr.UnknownValueError:
            return None, "unknown"
        except sr.RequestError as e:
            print(f"Speech recognition error: {e}")
            return None, "en"
            
    except Exception as e:
        print(f"Error in speech_to_text: {e}")
        return None, "en"

def detect_language_from_text(text: str) -> str:
    """
    Detect language from text using langdetect.
    
    Returns:
        Language code (e.g., 'en', 'es', 'fr')
    """
    if not LANGDETECT_AVAILABLE:
        return "en"  # Default to English
    
    try:
        detected = detect(text)
        return detected
    except LangDetectException:
        return "en"
    except Exception:
        return "en"

def get_language_name(language_code: str) -> str:
    """Convert language code to readable name."""
    language_names = {
        'en': 'English',
        'es': 'Spanish',
        'fr': 'French',
        'de': 'German',
        'hi': 'Hindi',
        'zh': 'Chinese',
        'ja': 'Japanese',
        'pt': 'Portuguese',
        'ru': 'Russian',
        'ar': 'Arabic',
        'it': 'Italian',
        'ko': 'Korean',
    }
    return language_names.get(language_code, language_code.upper())

def record_audio(duration: int = 5, sample_rate: int = 44100, chunk_size: int = 1024) -> Optional[bytes]:
    """
    Record audio from microphone in real-time.
    
    Args:
        duration: Recording duration in seconds
        sample_rate: Sample rate for audio recording
        chunk_size: Chunk size for audio buffer
    
    Returns:
        Audio data as bytes (WAV format) or None if recording fails
    """
    if not PYAUDIO_AVAILABLE or pyaudio is None:
        return None
    
    try:
        audio = pyaudio.PyAudio()
        
        # Open audio stream
        stream = audio.open(
            format=pyaudio.paInt16,
            channels=1,
            rate=sample_rate,
            input=True,
            frames_per_buffer=chunk_size
        )
        
        frames = []
        
        # Record audio
        for _ in range(0, int(sample_rate / chunk_size * duration)):
            data = stream.read(chunk_size)
            frames.append(data)
        
        # Stop and close stream
        stream.stop_stream()
        stream.close()
        audio.terminate()
        
        # Convert to WAV format
        wav_buffer = io.BytesIO()
        with wave.open(wav_buffer, 'wb') as wf:
            wf.setnchannels(1)
            wf.setsampwidth(audio.get_sample_size(pyaudio.paInt16))
            wf.setframerate(sample_rate)
            wf.writeframes(b''.join(frames))
        
        wav_buffer.seek(0)
        return wav_buffer.read()
        
    except Exception as e:
        print(f"Error recording audio: {e}")
        return None

def save_recorded_audio(audio_bytes: bytes, order_id: str) -> str:
    """Save recorded audio bytes to file."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{order_id}_recorded_{timestamp}.wav"
    filepath = AUDIO_DIR / filename
    
    with open(filepath, "wb") as f:
        f.write(audio_bytes)
    
    return str(filepath)

