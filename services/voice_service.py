import io
import numpy as np
import soundfile as sf
import streamlit as st
import torch

from transformers import (
    WhisperProcessor,
    WhisperForConditionalGeneration
)


# =====================================================
# MILLIE WHISPER CONFIGURATION
# =====================================================

MODEL_NAME = "openai/whisper-base"

WHISPER_LANGUAGES = {
    "English": "english",
    "Tamil": "tamil",
    "Telugu": "telugu",
    "Hindi": "hindi",
    "Kannada": "kannada",
    "Malayalam": "malayalam",
    "Bengali": "bengali",
    "Marathi": "marathi",
    "Gujarati": "gujarati",
    "Punjabi": "punjabi",
    "Urdu": "urdu",
    "French": "french",
    "German": "german",
    "Spanish": "spanish",
    "Portuguese": "portuguese",
    "Italian": "italian",
    "Dutch": "dutch",
    "Russian": "russian",
    "Polish": "polish",
    "Swedish": "swedish",
    "Norwegian": "norwegian",
    "Danish": "danish",
    "Finnish": "finnish",
    "Greek": "greek",
    "Ukrainian": "ukrainian",
    "Romanian": "romanian",
    "Czech": "czech",
    "Hungarian": "hungarian",
    "Turkish": "turkish",
    "Arabic": "arabic",
    "Mandarin Chinese": "chinese",
    "Japanese": "japanese",
    "Korean": "korean",
    "Indonesian": "indonesian",
    "Thai": "thai",
    "Vietnamese": "vietnamese"
}


# =====================================================
# LOAD WHISPER MODEL ONCE
# =====================================================

@st.cache_resource(show_spinner=False)
def load_whisper_model():

    torch.set_num_threads(4)

    processor = WhisperProcessor.from_pretrained(
        MODEL_NAME
    )

    model = WhisperForConditionalGeneration.from_pretrained(
        MODEL_NAME
    )

    model.eval()

    return processor, model


# =====================================================
# SPEECH TO TEXT
# =====================================================

def transcribe_audio(audio_file, language="English"):

    if audio_file is None:
        raise ValueError("No audio recording was provided.")

    audio_bytes = audio_file.getvalue()

    audio, sample_rate = sf.read(
        io.BytesIO(audio_bytes),
        dtype="float32"
    )

    # Convert stereo recording to mono
    if audio.ndim == 2:
        audio = np.mean(audio, axis=1)

    # Streamlit recording should use 16000 Hz
    if sample_rate != 16000:
        raise ValueError(
            f"Expected 16000 Hz audio, received {sample_rate} Hz."
        )

    if audio.size == 0:
        raise ValueError("The recording is empty.")

    # Keep recordings within 30 seconds
    audio = audio[:16000 * 30]

    processor, model = load_whisper_model()

    inputs = processor(
        audio,
        sampling_rate=16000,
        return_tensors="pt"
    )

    language_code = WHISPER_LANGUAGES.get(
        language,
        "english"
    )

    forced_decoder_ids = processor.get_decoder_prompt_ids(
        language=language_code,
        task="transcribe"
    )

    with torch.inference_mode():

        predicted_ids = model.generate(
            inputs.input_features,
            forced_decoder_ids=forced_decoder_ids,
            max_new_tokens=128
        )

    transcript = processor.batch_decode(
        predicted_ids,
        skip_special_tokens=True
    )[0]

    return transcript.strip()