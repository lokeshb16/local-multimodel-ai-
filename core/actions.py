import subprocess
import webbrowser
import datetime
from typing import Optional

def execute_command(text: str) -> Optional[str]:
    """
    Parses the transcribed text for system commands (opening apps, time/date, searching web).
    Returns a confirmation string if a command was executed, otherwise returns None.
    """
    text_lower = text.lower()
    
    # Check for KAAL wake word variations
    wake_words = ["kaal", "kal", "kall", "काल"]
    has_wake_word = any(w in text_lower for w in wake_words)
    
    # 1. Open Common Apps
    if "open chrome" in text_lower or "क्रोम खोलो" in text_lower:
        subprocess.Popen(["start", "chrome"], shell=True)
        return "Opening Google Chrome for you."
        
    if "open notepad" in text_lower or "नोटपैड खोलो" in text_lower:
        subprocess.Popen(["notepad.exe"])
        return "Opening Notepad."
        
    if "open calculator" in text_lower or "open calc" in text_lower or "कैलकुलेटर खोलो" in text_lower:
        subprocess.Popen(["calc.exe"])
        return "Opening the Calculator."
        
    if "open vs code" in text_lower or "open vscode" in text_lower or "open visual studio code" in text_lower:
        subprocess.Popen(["code"], shell=True)
        return "Opening Visual Studio Code."
        
    if "open youtube" in text_lower or "यूट्यूब खोलो" in text_lower or "youtube kholo" in text_lower:
        webbrowser.open("https://www.youtube.com/results?search_query=lofi+chill+beats")
        return "Opening YouTube for some lofi chill beats."
        
    # 2. Time and Date
    if "what time is it" in text_lower or "current time" in text_lower:
        now = datetime.datetime.now()
        return f"The current time is {now.strftime('%I:%M %p')}."
        
    if "what is today's date" in text_lower or "current date" in text_lower or "what day is it" in text_lower:
        now = datetime.datetime.now()
        return f"Today's date is {now.strftime('%B %d, %Y')}."
        
    # 3. Web Search
    if "search for" in text_lower:
        # Extract the query string after "search for"
        query = text_lower.split("search for", 1)[1]
        
        # Remove "on google" if the user said it
        if "on google" in query:
            query = query.replace("on google", "")
            
        query = query.strip()
        
        if query:
            webbrowser.open(f"https://www.google.com/search?q={query}")
            return f"Searching Google for {query}."
            
    # 4. No matching command
    return None
