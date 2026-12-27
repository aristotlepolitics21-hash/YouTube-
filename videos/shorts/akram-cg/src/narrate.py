"""English narration through ElevenLabs, one request, with character timings -> audio/narration.mp3, audio/words.json"""
import json, base64, subprocess, sys, os
VOICE = sys.argv[1] if len(sys.argv) > 1 else 'nPczCjzI2devNBz1zQrb'
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(__file__), '../audio/narration')
LINES = ["Melbourne, 1992. The World Cup final. Pakistan against England.", "And the ball is in the hand of Wasim Akram... the Sultan of Swing.",
         "England need two hundred and fifty. They are 141 for 4, and fighting back.", "Allan Lamb is on strike. Akram comes from round the wicket.",
         "The ball angles in... and then, it swings away, late! It beats the bat... and hits the off stump!",
         "Next ball. New batsman, Chris Lewis.", "This one starts wide... and swings back in! Inside edge... and he's bowled! First ball!",
         "Two dream deliveries. Two wickets. England, 141 for 6.", "They never recovered. Pakistan won by twenty-two runs, champions of the world for the first time!",
         "And the player of the match? Wasim Akram... the Sultan of Swing."]
T = ' '.join(LINES)
r = subprocess.run(['curl', '-sS', '-m', '100', f'https://api.elevenlabs.io/v1/text-to-speech/{VOICE}/with-timestamps?output_format=mp3_44100_128', '-H', 'xi-api-key: dummy', '-H', 'content-type: application/json', '-d',
                    json.dumps(dict(text=T, model_id='eleven_multilingual_v2', seed=7, voice_settings=dict(stability=.42, similarity_boost=.8, style=.35, speed=1.08)))], capture_output=True, text=True).stdout
d = json.loads(r)
if 'audio_base64' not in d: sys.exit(r[:600])
open(OUT + '.mp3', 'wb').write(base64.b64decode(d['audio_base64'])); a = d['alignment']; c, s, e = a['characters'], a['character_start_times_seconds'], a['character_end_times_seconds']
W, i, out = [], 0, []
for li, L in enumerate(LINES):
    for w in L.split(): W.append([li, w, round(s[i], 2), round(e[i + len(w) - 1], 2)]); i += len(w) + 1
assert len(c) == len(T), (len(c), len(T))
json.dump(W, open(OUT + '.words.json', 'w'), ensure_ascii=False)
for li, L in enumerate(LINES): x = [w for w in W if w[0] == li]; print(li, x[0][2], x[-1][3], ' '.join(f'{w[1]}@{w[2]}' for w in x))
