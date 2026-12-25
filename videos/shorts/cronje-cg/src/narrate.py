"""Hindi narration through ElevenLabs, one request, with character timings -> audio/narration.mp3, audio/words.json"""
import json, base64, subprocess, sys, os
VOICE = sys.argv[1] if len(sys.argv) > 1 else 'nPczCjzI2devNBz1zQrb'
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(__file__), '../audio/narration')
LINES = ['यह था साउथ अफ़्रीका का गोल्डन बॉय, हैंसी क्रोनिए।', 'कप्तान ऐसा, कि खुद नेल्सन मंडेला ने तारीफ़ की।', 'लेकिन एक कमज़ोरी थी... पैसा।',
         'सट्टेबाज़ पैसे लेकर आते, और क्रोनिए सुनते भी थे। एक बार तो मैच हारने का ऑफ़र, पूरी टीम के सामने रख दिया!',
         'जनवरी दो हज़ार, सेंचुरियन। इंग्लैंड के ख़िलाफ़ टेस्ट मैच, बारिश ने लगभग ख़त्म कर दिया था।', 'क्रोनिए ने इंग्लैंड के कप्तान से कहा, चलो, दोनों टीमें एक-एक पारी छोड़ देती हैं।',
         'इंग्लैंड जीत गया, और दुनिया ने क्रोनिए की खेल भावना को सलाम किया।', 'लेकिन सच? एक सट्टेबाज़ से मिले करीब पाँच हज़ार पाउंड, और एक लेदर जैकेट।',
         'फिर, दिल्ली पुलिस एक सट्टेबाज़ का फ़ोन सुन रही थी। और दूसरी तरफ़ आवाज़ थी... क्रोनिए की।', 'पहले इनकार, फिर कबूलनामा, और क्रिकेट से उम्र भर का बैन।',
         'दो साल बाद, एक विमान हादसे में उनकी मौत हो गई। उम्र, सिर्फ़ बत्तीस साल।', 'हीरो बनने में सालों लगे। गिरने में, बस एक फ़ोन कॉल।']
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
