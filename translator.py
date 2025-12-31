"""
Translation module using HuggingFace or Ollama models.
"""
import os
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

# HuggingFace
try:
    from huggingface_hub import InferenceClient
    HUGGINGFACE_AVAILABLE = True
except ImportError:
    InferenceClient = None
    HUGGINGFACE_AVAILABLE = False

# Ollama
try:
    from langchain_ollama import ChatOllama
    OLLAMA_AVAILABLE = True
except ImportError:
    ChatOllama = None
    OLLAMA_AVAILABLE = False

def translate_with_huggingface(text: str, source_lang: str, target_lang: str = "en") -> Optional[str]:
    """Translate text using HuggingFace models."""
    if not HUGGINGFACE_AVAILABLE or InferenceClient is None:
        return None
    
    try:
        api_token = os.getenv("HUGGINGFACE_API_TOKEN")
        client = InferenceClient(token=api_token)
        
        # Format prompt for translation
        if source_lang == target_lang:
            return text  # No translation needed
        
        source_lang_name = get_language_name(source_lang)
        target_lang_name = get_language_name(target_lang)
        
        # Use text generation with translation prompt
        prompt = f"Translate the following text from {source_lang_name} to {target_lang_name}:\n\n{text}\n\nTranslation:"
        
        # Try multiple models
        models_to_try = [
            "google/flan-t5-base",
            "google/flan-t5-large",
            "t5-base",
        ]
        
        for model_name in models_to_try:
            try:
                response = client.text_generation(
                    prompt=prompt,
                    model=model_name,
                    max_new_tokens=300,
                    temperature=0.3
                )
                if response:
                    translated = str(response).strip()
                    # Clean up response (remove prompt if included)
                    if translated.startswith("Translation:"):
                        translated = translated.replace("Translation:", "").strip()
                    return translated
            except Exception as e:
                continue
        
        return None
    except Exception as e:
        print(f"HuggingFace translation error: {e}")
        return None

def translate_with_ollama(text: str, source_lang: str, target_lang: str = "en") -> Optional[str]:
    """Translate text using Ollama models."""
    if not OLLAMA_AVAILABLE or ChatOllama is None:
        return None
    
    try:
        # Try multiple Ollama models
        models_to_try = ["mistral:latest", "llama3.1:latest", "gemma:2b"]
        
        for model_name in models_to_try:
            try:
                llm = ChatOllama(model=model_name, temperature=0.3)
                
                source_lang_name = get_language_name(source_lang)
                target_lang_name = get_language_name(target_lang)
                
                prompt = f"""Translate the following text from {source_lang_name} to {target_lang_name}.
                
Text to translate: {text}

Translation:"""
                
                response = llm.invoke(prompt)
                
                if hasattr(response, 'content'):
                    return response.content.strip()
                else:
                    return str(response).strip()
            except:
                continue
        
        return None
    except Exception as e:
        print(f"Ollama translation error: {e}")
        return None

def translate_text(text: str, source_lang: str, target_lang: str = "en", 
                   use_huggingface: bool = True) -> Optional[str]:
    """
    Translate text using the specified provider.
    
    Args:
        text: Text to translate
        source_lang: Source language code
        target_lang: Target language code (default: 'en')
        use_huggingface: If True, use HuggingFace; else use Ollama
    
    Returns:
        Translated text or None if translation fails
    """
    if source_lang == target_lang:
        return text
    
    if use_huggingface and HUGGINGFACE_AVAILABLE:
        result = translate_with_huggingface(text, source_lang, target_lang)
        if result:
            return result
    
    # Fallback to Ollama
    if OLLAMA_AVAILABLE:
        result = translate_with_ollama(text, source_lang, target_lang)
        if result:
            return result
    
    return None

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

