import asyncio
import io
import edge_tts
import pygame

VOICE = "en-US-GuyNeural"

async def _generate_audio(text: str) -> bytes:
    """
    Asynchronously generates audio bytes from text using edge-tts.
    """
    communicate = edge_tts.Communicate(text, VOICE)
    audio_data = bytearray()
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            audio_data.extend(chunk["data"])
    return bytes(audio_data)

def speak(text: str):
    """
    Synchronous wrapper to speak text aloud using edge-tts and pygame.
    Plays audio directly from memory without saving to disk.
    """
    # Generate MP3 audio data in memory
    audio_data = asyncio.run(_generate_audio(text))
    
    # Initialize pygame mixer if not already initialized
    if not pygame.mixer.get_init():
        pygame.mixer.init()
        
    # Load the audio bytes directly via BytesIO
    audio_file = io.BytesIO(audio_data)
    pygame.mixer.music.load(audio_file)
    
    # Play the audio and block until it finishes
    pygame.mixer.music.play()
    while pygame.mixer.music.get_busy():
        pygame.time.Clock().tick(10)
