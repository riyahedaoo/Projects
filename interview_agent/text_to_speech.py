from gtts import gTTS
from pydub import AudioSegment
from pydub.playback import play
import os

def speak_text(text):
    tts = gTTS(text)
    tts.save("feedback.mp3")
    audio = AudioSegment.from_mp3("feedback.mp3")
    play(audio.speedup(playback_speed=1.25))
    os.remove("feedback.mp3")

# speak_text('Explain the difference between bias and variance.')