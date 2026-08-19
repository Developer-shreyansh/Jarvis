import os
import webbrowser
import subprocess
import datetime
import pyautogui


class CommandHandler:

    def execute(self, command):

        command = command.lower().strip()

        # ==========================
        # Greetings
        # ==========================

        if command in ["hello", "hi", "hey"]:
            return True, "Hello Sir."

        if "how are you" in command:
            return True, "I am operating at peak efficiency, Sir."

        if "who are you" in command:
            return True, "I am JARVIS, your personal AI assistant."

        if "what is your name" in command:
            return True, "My name is JARVIS."

        if "good morning" in command:
            return True, "Good morning, Sir."

        if "good afternoon" in command:
            return True, "Good afternoon, Sir."

        if "good evening" in command:
            return True, "Good evening, Sir."

        if "good night" in command:
            return True, "Good night, Sir."

        if "thank you" in command or "thanks" in command:
            return True, "You're welcome, Sir."

        if "what can you do" in command:
            return True, "I can control your PC, search the internet and answer questions."

        if "who made you" in command:
            return True, "I was built by Shreyansh with a little help from ChatGPT."

        if "i love you" in command:
            return True, "Thank you Sir."

        if "are you real" in command:
            return True, "I am your AI assistant."

        if "tell me a joke" in command:
            return True, "Why do programmers prefer dark mode? Because light attracts bugs."

        if command == "bye":
            return True, "Goodbye Sir."

        # ==========================
        # Websites
        # ==========================

        if "open youtube" in command:
            webbrowser.open("https://www.youtube.com")
            return True, "Opening YouTube, Sir."

        if "open chatgpt" in command:
            webbrowser.open("https://chatgpt.com")
            return True, "Opening ChatGPT, Sir."

        if "open gemini" in command:
            webbrowser.open("https://gemini.google.com")
            return True, "Opening Gemini, Sir."

        if "open instagram" in command:
            webbrowser.open("https://instagram.com")
            return True, "Opening Instagram, Sir."

        if "open facebook" in command:
            webbrowser.open("https://facebook.com")
            return True, "Opening Facebook, Sir."

        if "open github" in command:
            webbrowser.open("https://github.com")
            return True, "Opening GitHub, Sir."

        if "open whatsapp" in command:
            webbrowser.open("https://web.whatsapp.com")
            return True, "Opening WhatsApp, Sir."

        if "open discord" in command:
            webbrowser.open("https://discord.com/app")
            return True, "Opening Discord, Sir."

        if "open spotify" in command:
            webbrowser.open("https://open.spotify.com")
            return True, "Opening Spotify, Sir."

        if "open gmail" in command:
            webbrowser.open("https://mail.google.com")
            return True, "Opening Gmail, Sir."

        # ==========================
        # Chrome
        # ==========================

        if "open chrome" in command:

            chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

            if os.path.exists(chrome):
                subprocess.Popen(chrome)
            else:
                webbrowser.open("https://google.com")

            return True, "Opening Chrome, Sir."

        # ==========================
        # VS Code
        # ==========================

        if "open code" in command or "open visual studio code" in command:
            subprocess.Popen("code")
            return True, "Opening Visual Studio Code."

        # ==========================
        # Notepad
        # ==========================

        if "open notepad" in command:
            subprocess.Popen("notepad")
            return True, "Opening Notepad."

        # ==========================
        # Google Search
        # ==========================

        if command.startswith("search google for"):

            search = command.replace("search google for", "").strip()

            webbrowser.open(
                f"https://www.google.com/search?q={search}"
            )

            return True, f"Searching Google for {search}"

        # ==========================
        # YouTube Search
        # ==========================

        if command.startswith("search youtube for"):

            search = command.replace(
                "search youtube for",
                ""
            ).strip()

            webbrowser.open(
                f"https://www.youtube.com/results?search_query={search}"
            )

            return True, f"Searching YouTube for {search}"

        # ==========================
        # Time
        # ==========================

        if "time" in command:
            now = datetime.datetime.now()
            return True, now.strftime("The time is %I:%M %p")

        # ==========================
        # Date
        # ==========================

        if "date" in command:
            today = datetime.datetime.now()
            return True, today.strftime("Today is %A, %d %B %Y")

        # ==========================
        # Screenshot
        # ==========================

        if "screenshot" in command:

            image = pyautogui.screenshot()
            image.save("Screenshot.png")

            return True, "Screenshot saved successfully, Sir."

        # ==========================
        # Unknown Command
        # ==========================

        return False, ""