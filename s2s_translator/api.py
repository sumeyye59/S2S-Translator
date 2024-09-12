from flask import Flask, request, jsonify,send_file
import deepl
import os
import io
from google.cloud import speech
from google.cloud import speech_v1p1beta1 as speech
from google.cloud.speech_v1p1beta1 import types
from flask_mysqldb import MySQL
from pydub import AudioSegment
import logging
import uuid
from werkzeug.utils import secure_filename
from google.cloud import texttospeech
RATE = 44100
CHUNK = 1024
auth_key = "6b373e6f-2061-4da3-a1c8-0bcc37e4de9d:fx" # DeepL API key https://www.deepl.com/en/your-account/keys
translator = deepl.Translator(auth_key)

voice_id_female = "v6FyINIoYIaiI5TZzUbu"  
voice_id_male="apSKTh7ETSRCGdbPJKAt"
xi_api_key = "sk_fc2b4c8e1b117be421ece3f3095315a66787e1f3f6b1c966" # ElevanLabs API key https://elevenlabs.io/app/speech-synthesis

client = speech.SpeechClient()

api = Flask(__name__)

# api.config['MYSQL_HOST'] = 'localhost'
# api.config['MYSQL_USER'] = 'root'
# api.config['MYSQL_PASSWORD'] = '1234'
# api.config['MYSQL_DB'] = 'languages'
# api.config['MYSQL_PORT'] = 3306
# mysql = MySQL(api)

def text_to_speech(text, lang, gender):
    # Google Cloud Text-to-Speech istemcisini oluşturun
    client = texttospeech.TextToSpeechClient()

    # Metin içeriğini tanımlayın
    synthesis_input = texttospeech.SynthesisInput(text=text)
    if(gender=="female"):
    # Ses özelliklerini yapılandırın
         voice = texttospeech.VoiceSelectionParams(
        language_code=lang,  # Ses dilini ayarlayın
        name=f"{lang}-Wavenet-A",  # Ses modelini ayarlayın
        ssml_gender=texttospeech.SsmlVoiceGender.FEMALE
       )
    
    elif(gender=="male"): # Ses özelliklerini yapılandırın
        voice = texttospeech.VoiceSelectionParams(
        language_code=lang,  # Ses dilini ayarlayın
        name=f"{lang}-Wavenet-A",  # Ses modelini ayarlayın
        ssml_gender=texttospeech.SsmlVoiceGender.MALE
        )
    # Ses çıktı özelliklerini ayarlayın
    audio_config = texttospeech.AudioConfig(
        audio_encoding=texttospeech.AudioEncoding.LINEAR16  # Ses dosyası formatı
    )

    # API çağrısını yapın
    response = client.synthesize_speech(
        input=synthesis_input,
        voice=voice,
        audio_config=audio_config
    )
        # Yanıtın başarılı olup olmadığını kontrol et
    if not response.audio_content:
            raise ValueError("Google TTS yanıtı boş dönüyor.")
        
    return io.BytesIO(response.audio_content)  


def convert_mp3_to_wav(mp3_bytes):
    # MP3 bytes verisini AudioSegment nesnesine yükle
    audio = AudioSegment.from_file(io.BytesIO(mp3_bytes), format="mp3")
    
    # WAV formatında bir BytesIO nesnesine dönüştürün
    wav_bytes_io = io.BytesIO()
    audio.export(wav_bytes_io, format="wav")
    #wav_bytes_io.seek(0)  # Okuma konumunu sıfırla
    return wav_bytes_io.getvalue()
    #return wav_bytes_io

def speech_to_text(file,langin):
    # Dosyayı oku ve Google Cloud API'ye gönder
    client = speech.SpeechClient()
    audio = speech.RecognitionAudio(content=file.read())

    config = speech.RecognitionConfig(
        encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,
        sample_rate_hertz=44100,
        language_code=langin,
    )

    response = client.recognize(config=config, audio=audio)
    transcript = ""

    for result in response.results:
        transcript += result.alternatives[0].transcript
    if not transcript :
        print("transcript boş") 
    else:
        print("transcript boş değil")
    return transcript 
#logging.basicConfig(level=logging.DEBUG)

@api.route('/process_audio', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
      return "No file part", 400
    data = request.form
    lang1 = data.get('langin','tr')
    lang2 = data.get('langout','it-IT')
    gender=data.get('gender','female')
    file = request.files['file']
    errors = []
    
    if 'file' not in request.files:
        errors.append("No file part found in the request.")
    else:
        file = request.files['file']
        if file.filename == '':
            errors.append("No selected file.")
    # cur = mysql.connection.cursor()
    # query = "SELECT langcode FROM languages.countries WHERE CountryName = %s"
    # cur.execute(query, (lang2,))
    # code = cur.fetchone()
    # cur.close()
    UPLOAD_FOLDER = 'C:\\Users\\Casper\\Desktop\\one\\audio'
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)

    # if not code:
    #     return jsonify({"error": "Country not found"}), 404
    # targetlang=code[0]
    transcript=speech_to_text(file,lang1)
    #metni belirtilen dile çevir
     #---son iki harfini al
    if(lang2=="en-US" or lang2=="pt-PT"):deeplang=lang2
    elif(lang2=="yue-HK"):deeplang="ZH-HANS"
    else:deeplang = lang2[-2:] 
    result = translator.translate_text(transcript, target_lang=deeplang)
    translated=result.text
    print(translated)
    #if(lang2=='ZH'):  lang2='yue-HK'
    audio_content=text_to_speech(translated,lang2,gender)
    #wav_data = convert_mp3_to_wav(audio_content.getvalue())
    
    random_filename = f"{uuid.uuid4()}.wav"
    file_path = os.path.join(UPLOAD_FOLDER, secure_filename(random_filename))

    # WAV verisini dosyaya kaydetme
    with open(file_path, 'wb') as f:
        f.write(audio_content.getvalue())

    # Yanıt olarak dosya yolu ve çevrilmiş metni JSON formatında döndür
    response = {
        "file_path": file_path,
        "translated_text": translated
    }
    
    return jsonify(response), 200
    
    
#sesi texte çevirme isteği
@api.route('/s2t',methods=['POST'])
def upload_f():
    if 'file' not in request.files:
      return "No file part", 400
    data = request.form
    langin = data.get('langin','tr')
    file = request.files['file']
   
    if file.filename == '':
        return "No selected file", 400
    transcript=speech_to_text(file,langin)
    return transcript
#texti sese çevirme isteği
@api.route('/t2s',methods=['POST'])
def upload_text():
    data = request.json
    txt=data['text']
    audio=text_to_speech(txt,"TR")
    return send_file(audio, mimetype='audio/wav')
    
if __name__ == "__main__":
    api.run(debug=True,port=5000)
