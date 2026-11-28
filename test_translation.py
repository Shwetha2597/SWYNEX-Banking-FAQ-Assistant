
import streamlit as st
import torch
from threading import RLock
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM


# =====================================================
# NLLB OFFLINE TRANSLATION CONFIGURATION
# =====================================================

MODEL_NAME = "facebook/nllb-200-distilled-600M"

LANGUAGES = {
    "English": "eng_Latn",
    "Tamil": "tam_Taml",
    "Telugu": "tel_Telu",
    "Hindi": "hin_Deva",
    "Kannada": "kan_Knda",
    "Malayalam": "mal_Mlym",
    "Bengali": "ben_Beng",
    "Marathi": "mar_Deva",
    "Gujarati": "guj_Gujr",
    "Punjabi": "pan_Guru",
    "Urdu": "urd_Arab",
    "French": "fra_Latn",
    "German": "deu_Latn",
    "Spanish": "spa_Latn",
    "Portuguese": "por_Latn",
    "Italian": "ita_Latn",
    "Dutch": "nld_Latn",
    "Russian": "rus_Cyrl",
    "Polish": "pol_Latn",
    "Swedish": "swe_Latn",
    "Norwegian": "nob_Latn",
    "Danish": "dan_Latn",
    "Finnish": "fin_Latn",
    "Greek": "ell_Grek",
    "Ukrainian": "ukr_Cyrl",
    "Romanian": "ron_Latn",
    "Czech": "ces_Latn",
    "Hungarian": "hun_Latn",
    "Turkish": "tur_Latn",
    "Arabic": "arb_Arab",
    "Mandarin Chinese": "zho_Hans",
    "Japanese": "jpn_Jpan",
    "Korean": "kor_Hang",
    "Indonesian": "ind_Latn",
    "Thai": "tha_Thai",
    "Vietnamese": "vie_Latn"
}


# Prevent simultaneous changes to the shared tokenizer.
MODEL_LOCK = RLock()


# =====================================================
# LOAD MODEL ONLY ONCE
# =====================================================

@st.cache_resource(show_spinner=False)
def load_translation_model():

    torch.set_num_threads(4)

    tokenizer = AutoTokenizer.from_pretrained(
        MODEL_NAME,
        src_lang="eng_Latn"
    )

    model = AutoModelForSeq2SeqLM.from_pretrained(
        MODEL_NAME
    )

    model.eval()

    return tokenizer, model


# =====================================================
# CACHED TRANSLATION
# =====================================================

@st.cache_data(
    ttl=86400,
    max_entries=5000,
    show_spinner=False
)
def _translate_cached(text, source_code, target_code):

    if not text:
        return text

    if source_code == target_code:
        return text

    tokenizer, model = load_translation_model()

    with MODEL_LOCK:

        tokenizer.src_lang = source_code

        inputs = tokenizer(
            str(text),
            return_tensors="pt",
            truncation=True,
            max_length=512
        )

        target_token_id = tokenizer.convert_tokens_to_ids(
            target_code
        )

        with torch.inference_mode():

            output = model.generate(
                **inputs,
                forced_bos_token_id=target_token_id,
                max_length=128,
                num_beams=3
            )

        translated_text = tokenizer.batch_decode(
            output,
            skip_special_tokens=True
        )[0]

    return translated_text


# =====================================================
# TRANSLATE BETWEEN LANGUAGES
# =====================================================

def translate_between(
    text,
    source_language="English",
    target_language="English"
):

    if not text:
        return text

    source_code = LANGUAGES.get(source_language)
    target_code = LANGUAGES.get(target_language)

    if not source_code or not target_code:
        return str(text)

    return _translate_cached(
        str(text),
        source_code,
        target_code
    )


# =====================================================
# TRANSLATE ENGLISH INTERFACE INTO SELECTED LANGUAGE
# =====================================================

def translate_text(text, language="English"):

    return translate_between(
        text,
        source_language="English",
        target_language=language
    )


# =====================================================
# TRANSLATE LIST OF TEXTS
# =====================================================

def translate_list(items, language="English"):

    return [
        translate_text(item, language)
        for item in items
    ]


# =====================================================
# TRANSLATE USER QUESTION INTO ENGLISH
# =====================================================

def translate_to_english(text, source_language="English"):

    return translate_between(
        text,
        source_language=source_language,
        target_language="English"
    )
