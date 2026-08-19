import asyncio
import edge_tts
import pygame
import os
import tempfile

VOICE = "en-US-AndrewNeural"

pygame.mixer.init()


class Speaker:

    def stop(self):
        try:
            pygame.mixer.music.stop()
            pygame.mixer.music.unload()
        except Exception:
            pass

    async def _generate(self, text):
        temp = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
        filename = temp.name
        temp.close()

        communicate = edge_tts.Communicate(
            text=text,
            voice=VOICE
        )
        await communicate.save(filename)
        return filename

    def speak(self, text):
        if not text or not str(text).strip():
            return

        self.stop()
        filename = None
        try:
            print(f"\nJarvis: {text}\n")
            filename = asyncio.run(self._generate(text))
            pygame.mixer.music.load(filename)
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                pygame.time.Clock().tick(10)
            pygame.mixer.music.unload()
        except Exception as e:
            print(f"Speech error: {e}")
        finally:
            if filename and os.path.exists(filename):
                try:
                    os.remove(filename)
                except Exception:
                    pass