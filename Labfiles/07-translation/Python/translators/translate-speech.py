import os
from dotenv import load_dotenv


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

        # Configure translation
        credential = DefaultAzureCredential()
        translation_cfg = speech_sdk.translation.SpeechTranslationConfig(
            endpoint=foundry_endpoint,
            token_credential=credential
            )
        translation_cfg.speech_recognition_language = "en-US"
        translation_cfg.add_target_language("es")
        translation_cfg.add_target_language("fr")
        translation_cfg.add_target_language("hi")
        audio_in_cgf = speech_sdk.audio.AudioConfig(use_default_microphone=True)
        translator = speech_sdk.translation.TranslationRecognizer(
            translation_config=translation_cfg,
            audio_config=audio_in_cgf
        )
        print(
            'Ready to translate from',
            translation_cfg.speech_recognition_language,
            'to',
            ', '
            .join(translation_cfg.target_languages),
            '...'
            )

        # Configure speech for synthesis of translations
        speech_cfg = speech_sdk.SpeechConfig(
            endpoint=foundry_endpoint,
            token_credential=credential
        )
        audio_out_cfg = speech_sdk.audio.AudioOutputConfig(use_default_speaker=True)
        voices = {
            "fr": "fr-FR-HenriNeural",
            "es": "es-ES-ElviraNeural",
            "hi": "hi-IN-SwaraNeural"
        }
        print('Ready to use speech service')

        # Translate user speech
        print('Speak now...')
        translation_result = translator.recognize_once_async().get()
        print(f"Translating '{translation_result.text}'")
        

        # Print and speak the translation results
        translations = translation_result.translations
        for translation_language in translations:
            
            print(f"{translation_language}: '{translations[translation_language]}'")
            
            speech_cfg.speech_synthesis_voice_name = voices.get(translation_language)
            audio_out_cfg = speech_sdk.audio.AudioOutputConfig(use_default_speaker=True)
            speech_synthesizer = speech_sdk.SpeechSynthesizer(speech_cfg, audio_out_cfg)
            speak = speech_synthesizer.speak_text_async(translations[translation_language]).get()
            if speak.reason != speech_sdk.ResultReason.SynthesizingAudioCompleted:
                print(speak.reason)

    except Exception as ex:
        print(ex)


if __name__ == "__main__":
    main()
