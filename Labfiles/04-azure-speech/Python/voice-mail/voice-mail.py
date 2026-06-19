from dotenv import load_dotenv
import os
from playsound3 import playsound

# Import namespaces
from azure.identity import DefaultAzureCredential
import azure.cognitiveservices.speech as speech_sdk


def main():
    try:
        # Clear the console
        os.system('cls' if os.name == 'nt' else 'clear')

        # Get Configuration Settings
        load_dotenv()
        foundry_endpoint = os.getenv('FOUNDRY_ENDPOINT')
        foundry_key = os.getenv('FOUNDRY_KEY')

        # Create speech_config using Entra ID authentication
        credential = DefaultAzureCredential()
        speech_config = speech_sdk.SpeechConfig(endpoint=foundry_endpoint, token_credential=credential)


        # Loop until user quits
        inputText = ""
        while inputText.lower() != "3":
            inputText = input("Choose an option:\n1: Record a greeting\n2: Transcribe messages\n3: Exit\n")
            if inputText != "3":
                if inputText == "1":
                    record_greeting(speech_config)
                elif inputText == "2":
                    transcribe_messages(speech_config)
                elif inputText == "3":
                    print("Exiting...")
                    return
                else:
                    print("Invalid option, please try again.")

    except Exception as ex:
        print(ex)

def clean_up_synthesizer(speech_tool:speech_sdk.SpeechSynthesizer|speech_sdk.SpeechRecognizer):
    if speech_tool is not None:
        speech_tool = None

def handle_cancellation(result:speech_sdk.SpeechRecognitionResult):
    cancellation_details = result.cancellation_details
    print("Speech recognition canceled: {}".format(cancellation_details.reason))
    if cancellation_details.reason == speech_sdk.CancellationReason.Error:
        print("Error details: {}".format(cancellation_details.error_details))

def process_result_reason(
        result:speech_sdk.SpeechRecognitionResult,
        output_file:str = "",
        speech_tool:speech_sdk.SpeechSynthesizer|speech_sdk.SpeechRecognizer = None):
    match result.reason:
        case speech_sdk.ResultReason.SynthesizingAudioCompleted:
            print(f"Greeting message synthesized to {output_file}")
        case speech_sdk.ResultReason.RecognizedSpeech:
            print(f"Transcription: {result.text}")
        case speech_sdk.ResultReason.NoMatch:
            print("No speech could be recognized.")
        case speech_sdk.ResultReason.Canceled:
            handle_cancellation(result)
        case speech_sdk.ResultReason.Error:
            handle_cancellation(result)
        case _:
            print("Unknown result reason.")

    clean_up_synthesizer(speech_tool)


# record_greeting function
def record_greeting(speech_config):
    print("Recording greeting...")

    # Get greeting message from user
    greeting_message = input("Enter your greeting message: ")


    # Synthesize the greeting message to an audio file
    output_file = "greeting.wav"
    audio_config = speech_sdk.audio.AudioOutputConfig(
        filename=output_file
        )
    speech_config.speech_synthesis_voice_name = "en-US-Ava:DragonHDLatestNeural"

    speech_synthesizer = speech_sdk.SpeechSynthesizer(
        speech_config=speech_config,
        audio_config=audio_config
        )
    
    result = speech_synthesizer.speak_text_async(greeting_message).get()

    process_result_reason(result, output_file, speech_synthesizer)


# transcribe_messages function
def transcribe_messages(speech_config):
    print("Transcribing messages...")
    
    messages_folder = 'messages'
    for file_name in os.listdir(messages_folder):
        if file_name.endswith('.wav'):
            print(f"\nTranscribing {file_name}...")
            file_path = os.path.join(messages_folder, file_name)
            playsound(file_path)

            # Transcribe the audio file
            audio_config = speech_sdk.audio.AudioConfig(filename=file_path)
            speech_recognizer = speech_sdk.SpeechRecognizer(
                speech_config=speech_config,
                audio_config=audio_config
                )
            result = speech_recognizer.recognize_once_async().get()

            process_result_reason(result, speech_tool=speech_recognizer)

if __name__ == "__main__":
    main()