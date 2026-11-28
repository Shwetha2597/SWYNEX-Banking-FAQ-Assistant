
import asyncio
import edge_tts


# =====================================================
# MILLIE VOICE CONFIGURATION
# =====================================================

VOICE_MAP = {
    "English": "en-IN-NeerjaNeural",
    "Tamil": "ta-IN-PallaviNeural",
    "Telugu": "te-IN-ShrutiNeural",
    "Hindi": "hi-IN-SwaraNeural",
    "Kannada": "kn-IN-SapnaNeural",
    "Malayalam": "ml-IN-SobhanaNeural",
    "Bengali": "bn-BD-NabanitaNeural",
    "Marathi": "mr-IN-AarohiNeural",
    "Gujarati": "gu-IN-DhwaniNeural",
    "Punjabi": "pa-IN-VaaniNeural",
    "Urdu": "ur-IN-GulNeural",
    "French": "fr-FR-DeniseNeural",
    "German": "de-DE-KatjaNeural",
    "Spanish": "es-ES-ElviraNeural",
    "Portuguese": "pt-BR-FranciscaNeural",
    "Italian": "it-IT-ElsaNeural",
    "Dutch": "nl-NL-ColetteNeural",
    "Russian": "ru-RU-SvetlanaNeural",
    "Polish": "pl-PL-ZofiaNeural",
    "Swedish": "sv-SE-SofieNeural",
    "Norwegian": "nb-NO-PernilleNeural",
    "Danish": "da-DK-ChristelNeural",
    "Finnish": "fi-FI-SelmaNeural",
    "Greek": "el-GR-AthinaNeural",
    "Ukrainian": "uk-UA-PolinaNeural",
    "Romanian": "ro-RO-AlinaNeural",
    "Czech": "cs-CZ-VlastaNeural",
    "Hungarian": "hu-HU-NoemiNeural",
    "Turkish": "tr-TR-EmelNeural",
    "Arabic": "ar-AE-FatimaNeural",
    "Mandarin Chinese": "zh-CN-XiaoxiaoNeural",
    "Japanese": "ja-JP-NanamiNeural",
    "Korean": "ko-KR-SunHiNeural",
    "Indonesian": "id-ID-GadisNeural",
    "Thai": "th-TH-PremwadeeNeural",
    "Vietnamese": "vi-VN-HoaiMyNeural"
}


# =====================================================
# GENERATE SPEECH AUDIO
# =====================================================

async def _generate_audio(text, voice):

    communicator = edge_tts.Communicate(
        text=str(text),
        voice=voice
    )

    audio_chunks = []

    async for chunk in communicator.stream():

        if chunk["type"] == "audio":
            audio_chunks.append(chunk["data"])

    if not audio_chunks:
        raise RuntimeError("No speech audio was generated.")

    return b"".join(audio_chunks)


# =====================================================
# PUBLIC SPEECH FUNCTION
# =====================================================

def generate_speech(text, language="English"):

    if not text:
        return None

    voice = VOICE_MAP.get(
        language,
        VOICE_MAP["English"]
    )

    return asyncio.run(
        _generate_audio(text, voice)
    )
