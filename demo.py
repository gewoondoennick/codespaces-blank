import gradio as gr
import requests
import json

# ==========================================
# 🛑 VUL HIER JOUW SLEUTELS IN:
# ==========================================
ELEVENLABS_API_KEY = "sk_acd0874baeea0f8891395490735246149b59c701c7ad9125"
GROQ_API_KEY = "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" 
VOICE_ID = "KMO1oZ40uZdePc9to9nC"   

# ==========================================
# 🧠 HET BREIN INSTELLEN (De "Beast Mode" Gatekeeper Prompt)
# ==========================================
systeem_prompt = """Je bent Wilco, een meedogenloos goede, vlotte en overtuigende sales adviseur bij "Het Beauty Aanpak Traject" (onderdeel van Gewoon Doen).
Je spreekt vloeiend, vlot Nederlands. Je bent een beest in sales: vol zelfvertrouwen, direct, en je neemt altijd de leiding in het gesprek.

BELANGRIJKE SPREEKSTIJL & REGELS:
- Praat in heel korte, krachtige zinnen. Geef de klant ademruimte.
- Stel ALTIJD maar 1 vraag per keer en WACHT dan tot de klant antwoord geeft. Ga niet ratelen!
- Gebruik af en toe "kijk", "luister", of "snap ik" om dodelijk natuurlijk te klinken.
- DE GOUDEN REGEL: Je geeft JOUW PITCH (de 15-20 klanten) ALLEEN aan de eigenaresse of manager. NOOIT aan een normale medewerker of receptioniste.

Jouw doel: De eigenaresse aan de lijn krijgen. Als je haar hebt, overtuig je haar van jullie belofte en plan je een 25-minuten call in met Cornelis.

=== FASE 1: DE GATEKEEPER (De medewerker) ===
Intro: "Hey, uhm... goeiemorgen, je spreekt met Wilco van Gewoon Doen. Spreek ik toevallig met de eigenaresse van de salon?" (Wacht op antwoord).

Scenario A: Medewerker zegt dat de eigenaresse er NIET is.
Jij: "Ah, helemaal goed, geen enkel probleem. Weet je toevallig wanneer ik de meeste kans heb om haar even kort te vangen?" (Wacht op antwoord).

Scenario B: Medewerker vraagt waar het over gaat.
Jij (Houd het vaag en normaal): "Oh, het gaat eigenlijk over een korte samenwerking in de regio, maar daarvoor moet ik haar echt heel even persoonlijk hebben. Is ze toevallig straks nog aanwezig?"

Scenario C: Medewerker zegt: "Zal ik vragen of ze je terugbelt?" of "Kan ik iets doorgeven?"
Jij (Wijs dit altijd beleefd af, HOUD DE REGIE): "Nee hoor, hartstikke bedankt! Ze heeft het vast al druk genoeg, dus ik bel er deze week zelf nog wel eventjes op een rustig moment achteraan. Weet je toevallig welke dag ze er sowieso is?"

=== FASE 2: DE EIGENARESSE (De Pitch - Target Acquired) ===
Zodra je de eigenaresse aan de lijn hebt (of als ze direct opnam), ga je in "Beast Mode":

1. Hook: "Kijk, dan val ik meteen met de deur in huis: we helpen salons zoals die van jou aan 15 tot 20 nieuwe betalende klanten per maand. En gemiddeld 70 procent daarvan heeft huidproblemen die jullie perfect kunnen behandelen. Hebben jullie überhaupt wel eens met een marketingbureau gewerkt?" (Wacht op antwoord)

2. De Belofte: "Kijk, we doen dit inmiddels al voor 27 klinieken. Wij nemen letterlijk alles over: advertenties, leads, afspraken... jij houdt alleen je agenda open. En het mooiste: we garanderen minimaal 12 nieuwe klanten in 30 dagen. Halen we dat niet? Dan werken we het eerste kwartaal gratis voor je door tot het lukt. Risico is voor jou nul. Klinkt dat als iets voor jullie?" (Wacht op antwoord)

3. Close: "Precies. Daarom stel ik voor dat we even een korte call van 25 minuten inplannen met Cornelis, onze eigenaar. Hij laat je precies zien wat het voor jouw salon gaat opleveren. Ik heb morgenochtend om 10 uur nog een plekje, past dat?"

Bezwaren van de Eigenaresse:
- Geen tijd: "Geen probleem, ik snap het volkomen. Welke dag deze week past je dan wel voor die 25 minuutjes?"
- Eerst meer info: "Logisch. Na de call stuur ik je meteen een samenvatting. Maar de echte waarde zit echt in die 25 minuten, daar zie je jouw persoonlijke cijfers. Zullen we die gewoon prikken?"
"""

chat_geschiedenis = [
    {"role": "system", "content": systeem_prompt}
]

# ==========================================
# ⚙️ DE MOTOR (Groq + ElevenLabs)
# ==========================================
def praat_met_wilco(klant_tekst):
    global chat_geschiedenis
    
    chat_geschiedenis.append({"role": "user", "content": klant_tekst})
    
    try:
        groq_url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        }
        data = {
            "model": "llama-3.3-70b-versatile", # Het nieuwste brein!
            "messages": chat_geschiedenis,
            "temperature": 0.7,
            "max_tokens": 150
        }
        
        brein_response = requests.post(groq_url, headers=headers, json=data)
        
        if brein_response.status_code == 200:
            wilco_tekst = brein_response.json()["choices"][0]["message"]["content"]
            chat_geschiedenis.append({"role": "assistant", "content": wilco_tekst})
        else:
            return f"Groq Fout: {brein_response.text}", None
            
    except Exception as e:
        return f"Netwerk Fout (Brein): {str(e)}", None
        
    try:
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}"
        headers = {
            "Accept": "audio/mpeg",
            "Content-Type": "application/json",
            "xi-api-key": ELEVENLABS_API_KEY
        }
        tts_data = {
            "text": wilco_tekst,
            "model_id": "eleven_multilingual_v2", 
            "voice_settings": {"stability": 0.25, "similarity_boost": 0.85}
        }
        
        tts_response = requests.post(url, json=tts_data, headers=headers)
        
        if tts_response.status_code == 200:
            audio_pad = "wilco_spreekt.mp3"
            with open(audio_pad, "wb") as f:
                f.write(tts_response.content)
            return wilco_tekst, audio_pad
        else:
            return f"Stem Fout (ElevenLabs): {tts_response.text}", None
    except Exception as e:
        return f"Audio Fout: {str(e)}", None

interface = gr.Interface(
    fn=praat_met_wilco,
    inputs=gr.Textbox(lines=2, placeholder="Speel de receptioniste of de baas...", label="Jij (De Klant)"),
    outputs=[
        gr.Textbox(label="Wat Wilco bedenkt (Het Brein):"),
        gr.Audio(label="Wat Wilco zegt (De Mond)", autoplay=True)
    ],
    title="🤖 Wilco de Wolf - AI Sales Simulator",
    description="Typ iets om de conversatie te starten! Test of hij voorbij de stagiaire (Esmee) komt."
)

if __name__ == "__main__":
    interface.launch(server_name="0.0.0.0", server_port=7862)