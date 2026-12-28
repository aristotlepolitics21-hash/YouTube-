"""Hindi narration (ElevenLabs, one request) with word timings; TRAP: Tease, Re-hook, Answer late, Push to next -> audio/narration.mp3 + captions.json"""
import json, base64, subprocess, sys, os
V = 'nPczCjzI2devNBz1zQrb'; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../audio/')
# spoken line, [(number of spoken words, caption)]
L = [('वर्ल्ड कप का फाइनल। करियर का आखिरी मैच।', [(4, 'World Cup ka FINAL'), (4, 'career ka aakhri match')]),                                                   # T
     ('और फुटबॉल के सबसे बड़े सितारे ने... ये कर दिया!', [(3, 'aur football ke'), (4, 'sabse bade sitaare ne'), (3, 'ye kar diya!')]),
     ('लेकिन उससे ठीक पहले, मातेरात्सी ने उनसे कहा क्या था?', [(4, 'lekin usse theek pehle'), (2, 'Materazzi ne'), (4, 'unse kaha kya tha?')]),
     ('नौ जुलाई, दो हज़ार छह। बर्लिन। फ्रांस बनाम इटली।', [(2, '9 July'), (3, '2006'), (1, 'Berlin'), (3, 'France vs Italy')]),
     ('सातवां मिनट। ज़िदान की पेनल्टी... क्रॉसबार से लगकर, गोल!', [(2, '7va minute'), (3, 'Zidane ki penalty...'), (3, 'crossbar se lagkar'), (1, 'GOAL!')]),
     ('उन्नीसवां मिनट। मातेरात्सी का हेडर... एक एक!', [(2, '19va minute'), (3, 'Materazzi ka header...'), (2, '1-1!')]),
     ('मैच पहुंचा एक्स्ट्रा टाइम में। और फिर, आया वो पल।', [(5, 'match pahuncha extra time mein'), (5, 'aur phir aaya wo pal')]),                                      # R
     ('मातेरात्सी ने उनकी जर्सी पकड़ी... फिर कुछ कहा।', [(5, 'Materazzi ne jersey pakdi...'), (3, 'phir kuch kaha')]),
     ('ज़िदान आगे बढ़े... रुके... मुड़े...', [(3, 'Zidane aage badhe...'), (1, 'ruke...'), (1, 'mude...')]),
     ('और सीने पर, दे मारा सिर!', [(3, 'aur seene par'), (3, 'de maara SIR!')]),
     ('पर असली ट्विस्ट? रेफरी ने कुछ देखा ही नहीं!', [(3, 'par asli twist?'), (6, 'referee ne dekha hi nahi!')]),                                                    # R
     ('तभी हेडसेट पर, चौथे अधिकारी की आवाज़ आई... मैंने देखा है!', [(3, 'tabhi headset par'), (5, 'fourth official ki aawaz aayi'), (3, '"maine dekha hai!"')]),
     ('रेड कार्ड! करियर, वहीं खत्म।', [(2, 'RED CARD!'), (3, 'career, wahin khatam')]),
     ('इटली पेनल्टी शूटआउट में जीता, पांच तीन से।', [(5, 'Italy shootout mein jeeta'), (3, '5-3 se')]),
     ('फिर भी, टूर्नामेंट के बेस्ट खिलाड़ी बने... ज़िदान।', [(2, 'phir bhi'), (5, 'tournament ke best khiladi...'), (1, 'ZIDANE')]),
     ('तो आखिर कहा क्या था? ज़िदान बोले, जर्सी चाहिए? बाद में दे दूंगा।', [(5, 'to aakhir kaha kya tha?'), (2, 'Zidane bole'), (2, '"jersey chahiye?'), (4, 'baad mein de dunga"')]),   # A
     ('मातेरात्सी ने खुद बताया, जवाब था... जर्सी नहीं, तुम्हारी बहन चाहिए।', [(4, 'Materazzi ne khud bataya'), (2, 'jawab tha...'), (2, '"jersey nahi'), (3, 'tumhari BEHEN chahiye"')]),
     ('और एक खिलाड़ी ने तो वर्ल्ड कप में, हाथ से गोल कर दिया! वो, अगले वीडियो में।', [(5, 'aur ek khiladi ne to'), (3, 'World Cup mein'), (5, 'HAATH se goal kar diya!'), (4, 'wo, agle video mein!')])]   # P
T = ' '.join(x[0] for x in L); C = '/root/work/zidane.raw.json'
if not os.path.exists(C) or '--new' in sys.argv:
    r = subprocess.run(['curl', '-sS', '-m', '110', f'https://api.elevenlabs.io/v1/text-to-speech/{V}/with-timestamps?output_format=mp3_44100_128', '-H', 'xi-api-key: dummy', '-H', 'content-type: application/json', '-d',
                        json.dumps(dict(text=T, model_id='eleven_multilingual_v2', seed=11, voice_settings=dict(stability=.38, similarity_boost=.8, style=.42, speed=1.17)))], capture_output=True, text=True).stdout
    if 'audio_base64' not in r: sys.exit(r[:600])
    open(C, 'w').write(r)
d = json.load(open(C)); a = d['alignment']; s, e = a['character_start_times_seconds'], a['character_end_times_seconds']; assert len(s) == len(T); open(OUT + 'narration.mp3', 'wb').write(base64.b64decode(d['audio_base64']))
i = 0; caps = []
for k, (t, cap) in enumerate(L):
    w = []
    for q in t.split(): w.append((s[i], e[i + len(q) - 1])); i += len(q) + 1
    assert sum(c[0] for c in cap) == len(w), (t, len(w)); q = 0; R = []
    for n, c in cap: R.append([round(w[q][0], 2), round(w[q + n - 1][1], 2), c]); q += n
    caps += R; print(k, ' | '.join(f'{c}@{x}-{y}' for x, y, c in R))
json.dump(caps, open(OUT + 'captions.json', 'w'))
