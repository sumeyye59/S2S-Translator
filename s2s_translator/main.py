import os
import requests
import pygame
from pydub import AudioSegment
from pydub.playback import play
from microphone import MicrophoneStream 
import keyboard
from os import system
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

def record_audio_to_mp3(filename):
    RATE = 44100
    CHUNK = 1024
    audio_data = bytearray()

    try:
        with MicrophoneStream(RATE, CHUNK) as stream:
            print("Mikrofon dinleniyor...")
            audio_generator = stream.generator()

            #start_time = time.time()
            print("Kaydı durdurmak için 'q' tuşuna basın...")
            while True:
                try:
                    for chunk in audio_generator:
                        audio_data.extend(chunk)
                       
                        if keyboard.is_pressed('q'):
                            print("Kayıt durduruldu.")
                            stream.closed = True
                            break
                    if stream.closed:
                        break    
                except KeyboardInterrupt:
                    print("Kayıt manuel olarak durduruldu.")
                    break

        print("Ses verisi işleniyor ve wav dosyasına kaydediliyor...")
        # AudioSegment ile bytearray verisini işleme
        audio_segment = AudioSegment(
            data=bytes(audio_data),
            sample_width=2,
            frame_rate=RATE,
            channels=1
        )
        # wav olarak kaydetme
        audio_segment.export(filename, format="wav")
        print(f"Ses kaydı {filename} dosyasına kaydedildi.")

    except Exception as e:
        print(f"Bir hata oluştu: {e}")

def play(file_path,lang):             
    print(f"{lang} dilinde oynatılıyor..")
    pygame.init()
    pygame.mixer.init()
    sound = pygame.mixer.Sound(file_path)
    import time
# Sesi çalmaya başlayın
    sound.play()
    pygame.time.wait(int(sound.get_length() * 1000))
    time.sleep(6)
    system("cls")
        
def send_audio_to_api(file_path, langin, langout,gender):
    url = 'http://127.0.0.1:5000/process_audio'
    files = {'file': open(file_path, 'rb')}
    data = { 'langin': langin, 'langout': langout, 'gender': gender}
    start_time = datetime.now()
    response = requests.post(url, files=files, data=data)
    end_time = datetime.now()
    print(f"Client sent for {langout} at {start_time}")
    print(f"Elapsed time for {langout}: {end_time - start_time}")
    if response.status_code == 200:
            response_data = response.json()
            print(f"Dosya yolu :", response_data.get("file_path"))
            print(f"Çevrilmiş metin :", response_data.get("translated_text"))
    else:
            print(f"İstek başarısız.")
    play(response_data.get("file_path"),langout)
    return response
      
def main():
    #record_audio_to_mp3("audio\\input.wav")  
    filepath='tr_2saniye.wav'
    gender="female"
    langin="tr"
    langouts = ['en-US']  # Çevirmek istediğiniz dillerin listesi
    send_audio_to_api( filepath, langin, langouts, gender)
    
    # with ThreadPoolExecutor(max_workers=1) as executor:
    #     futures = [
    #          executor.submit(send_audio_to_api, filepath, langin, langout, gender)
    #          for langout in langouts
    #      ]
        # for future in futures:
        #    print(future.result())
        
    pygame.mixer.quit()
    pygame.quit() 
            
if __name__ == '__main__':
    main()