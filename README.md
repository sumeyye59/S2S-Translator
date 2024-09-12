# S2S Translator
  speech to speech translation application
## 1.	Set up a virtual environment:
python3 -m venv env
source env/bin/activate  # On Windows use `env\Scripts\activate`
## 2.	Install the required Python packages:
pip install google-cloud-speech pyaudio deepl requests pygame
## 3.	Install Google Cloud SDK: Follow the installation instructions for your operating system here.
## 4.	Authenticate with Google Cloud:
gcloud auth login
gcloud auth application-default login
## 5.	Enable the Google Cloud Speech-to-Text API:
gcloud services enable speech.googleapis.com
## 6.	Set up API keys: Replace the placeholder values in the script with your actual DeepL and ElevenLabs API keys.
auth_key = "your-deepl-auth-key"
xi_api_key = "your-elevenlabs-api-key"
## Running the Application
To run the application, simply execute the main.py

## Dependencies
Ensure you have the following libraries installed:
•	google-cloud-speech
•	pyaudio
•	deepl
•	requests
•	pygame
You can install these dependencies using the following command:
pip install google-cloud-speech pyaudio deepl requests pygame


