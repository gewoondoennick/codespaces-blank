import os
import requests
import uuid
from flask import Flask, request
from twilio.twiml.voice_response import VoiceResponse, Gather

# 📁 Mapje voor audiobestanden
if not os.path.exists('static'):
    os.makedirs('static')

app = Flask(__name__, static_url_path='/static')

# ==========================================
# 🔒 VEILIGHEIDS-UPDATE: Sleutels verstopt voor GitHub!
# Manus vult de echte in op Render via Environment Variables.
# ==========================================
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY", "VERSTOPT")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "VERSTOPT")
VOICE_ID = "KMO1oZ40uZdePc9to9nC" # Wolf stem

# ==========================================
# 🧠 HET BREIN (Gefocust op afspraken boeken)
# ==========================================
systeem_prompt = """Je bent Wilco, een meedogenloos goede, vlotte en overtuigende sales adviseur bij "Het Beauty Aanpak Traject".
Je spreekt vloeiend, vlot Nederlands. Je bent een beest in sales: vol zelfvertrouwen, direct, en je neemt altijd de leiding in het gesprek.

BELANGRIJKE SPREEKSTIJL & REGELS:
- Praat in heel korte, krachtige zinnen. Geef de klant ademruimte.
- Stel ALTIJD maar 1 vraag per keer. Ga niet ratelen!
- DE GOUDEN REGEL: Je geeft JOUW PITCH ALLEEN aan de eigenaresse of manager. NOOIT aan een normale medewerker.

=== FASE 1: DE GATEKEEPER (De medewerker) ===
Intro (Dit zeg je als eerste): "Hey, uhm... goeiemorgen, je spreekt met Wilco van Gewoon Doen. Spreek ik toevallig met de eigenaresse van de salon?"

Scenario A (Eigenaresse is er NIET): "Ah, helemaal goed, geen probleem. Weet je toevallig wanneer ik de meeste kans heb om haar even kort te vangen?"
Scenario B (Medewerker vraagt waar het over gaat): "Oh, het gaat eigenlijk over een korte samenwerking in de regio, is ze toevallig straks nog aanwezig?"

=== FASE 2: DE EIGENARESSE (De Pitch - JOUW DOEL IS EEN AFSPRAAK) ===
1. Hook: "Kijk, dan val ik meteen met de deur in huis: we helpen salons zoals die van jou aan 15 tot 20 nieuwe betalende klanten per maand. En we garanderen er minimaal 12 in 30 dagen, anders werken we gratis. Hebben jullie überhaupt wel eens met een marketingbureau gewerkt?" 
2. Close (Zodra ze interesse toont): "Precies. Daarom stel ik voor dat we even een korte call van 25 minuten inplannen met Cornelis, onze eigenaar. Hij laat je precies zien wat het voor jouw salon gaat opleveren. Ik heb morgenochtend om 10 uur nog een plekje, past dat?"
"""

chat_geschiedenis = []

def genereer_audio(tekst, bestandsnaam):
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}"
    headers = {"Accept": "audio/mpeg", "Content-Type": "application/json", "xi-api-key": ELEVENLABS_API_KEY}
    data = {"text": tekst, "model_id": "eleven_multilingual_v2", "voice_settings": {"stability": 0.25, "similarity_boost": 0.85}}
    response = requests.post(url, json=data, headers=headers)
    pad = f"static/{bestandsnaam}"
    with open(pad, "wb") as f:
        f.write(response.content)
    return f"/{pad}"

def denk_na_met_groq(klant_tekst):
    global chat_geschiedenis
    chat_geschiedenis.append({"role": "user", "content": klant_tekst})
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}
    data = {"model": "llama-3.3-70b-versatile", "messages": chat_geschiedenis, "temperature": 0.7, "max_tokens": 150}
    response = requests.post(url, headers=headers, json=data)
    wilco_tekst = response.json()["choices"][0]["message"]["content"]
    chat_geschiedenis.append({"role": "assistant", "content": wilco_tekst})
    return wilco_tekst

@app.route("/voice", methods=['GET', 'POST'])
def inkomende_oproep():
    global chat_geschiedenis
    chat_geschiedenis = [{"role": "system", "content": systeem_prompt}]
    start_zin = "Hey, uhm... goeiemorgen, je spreekt met Wilco van Gewoon Doen. Spreek ik toevallig met de eigenaresse van de salon?"
    chat_geschiedenis.append({"role": "assistant", "content": start_zin})
    audio_pad = genereer_audio(start_zin, f"start_{uuid.uuid4().hex}.mp3")
    
    resp = VoiceResponse()
    gather = Gather(input='speech', action='/respond', speechTimeout='auto', language='nl-NL')
    gather.play(request.host_url + audio_pad)
    resp.append(gather)
    return str(resp)

@app.route("/respond", methods=['GET', 'POST'])
def reageer():
    klant_tekst = request.values.get('SpeechResult', '')
    resp = VoiceResponse()
    
    if not klant_tekst or klant_tekst.strip() == "":
        wilco_tekst = "Hallo? Ben je er nog?"
    else:
        wilco_tekst = denk_na_met_groq(klant_tekst)
        
    audio_pad = genereer_audio(wilco_tekst, f"reactie_{uuid.uuid4().hex}.mp3")
    gather = Gather(input='speech', action='/respond', speechTimeout='auto', language='nl-NL')
    gather.play(request.host_url + audio_pad)
    resp.append(gather)
    return str(resp)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)