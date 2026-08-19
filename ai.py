from google import genai
from config import *

client = genai.Client(api_key=API_KEY)


class AI:

    def ask(self, prompt):

        try:

            response = client.models.generate_content(

                model="models/gemini-3.6-flash",

                contents=f"""
You are JARVIS.

You are intelligent.

You are professional.

You always answer naturally.

User said:

{prompt}
"""

            )

            return response.text

        except Exception as e:

            return f"AI Error: {e}"