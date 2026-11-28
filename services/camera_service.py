
import io
import threading

import av
import numpy as np
import soundfile as sf


class LatestFrameStore:

    def __init__(self):
        self._lock = threading.Lock()
        self._latest_frame = None
        self._audio_chunks = []
        self._audio_sample_count = 0
        self._audio_resampler = av.AudioResampler(
            format="s16",
            layout="mono",
            rate=16000
        )

    # ==========================================
    # CAMERA FRAME
    # ==========================================

    def process_video_frame(self, frame):

        image = frame.to_ndarray(format="bgr24")

        with self._lock:
            self._latest_frame = image.copy()

        return frame

    def get_latest_frame(self):

        with self._lock:
            if self._latest_frame is None:
                return None

            return self._latest_frame.copy()

    # ==========================================
    # MICROPHONE AUDIO
    # ==========================================

    def process_audio_frame(self, frame):

        with self._lock:

            converted_frames = self._audio_resampler.resample(frame)

            for converted in converted_frames:

                samples = converted.to_ndarray().reshape(-1)

                if samples.size:

                    samples = samples.copy()

                    self._audio_chunks.append(samples)
                    self._audio_sample_count += len(samples)

            # Keep only the latest 30 seconds
            maximum_samples = 16000 * 30

            while self._audio_sample_count > maximum_samples:

                overflow = (
                    self._audio_sample_count - maximum_samples
                )

                first_chunk = self._audio_chunks[0]

                if len(first_chunk) <= overflow:

                    self._audio_chunks.pop(0)
                    self._audio_sample_count -= len(first_chunk)

                else:

                    self._audio_chunks[0] = first_chunk[overflow:]
                    self._audio_sample_count -= overflow

        return frame

    # ==========================================
    # CONVERT RECORDING TO WAV
    # ==========================================

    def get_audio_file(self):

        with self._lock:

            if not self._audio_chunks:
                return None

            audio_data = np.concatenate(
                self._audio_chunks
            ).astype(np.int16)

        wav_buffer = io.BytesIO()

        sf.write(
            wav_buffer,
            audio_data,
            16000,
            format="WAV",
            subtype="PCM_16"
        )

        wav_buffer.seek(0)

        return wav_buffer

    def clear_audio(self):

        with self._lock:

            self._audio_chunks.clear()
            self._audio_sample_count = 0

    def clear(self):

        with self._lock:

            self._latest_frame = None
            self._audio_chunks.clear()
            self._audio_sample_count = 0
