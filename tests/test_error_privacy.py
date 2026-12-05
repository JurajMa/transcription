import unittest
import io
import wave
from types import SimpleNamespace
from unittest.mock import patch

from fastapi.testclient import TestClient
from app import app, service


class ErrorPrivacyTests(unittest.TestCase):
    def test_upload_transcription_with_mocked_openai(self):
        audio = io.BytesIO()
        with wave.open(audio, 'wb') as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(16000)
            wav.writeframes(b'\0\0' * 16000)
        client = SimpleNamespace(audio=SimpleNamespace(transcriptions=SimpleNamespace(
            create=lambda **kwargs: SimpleNamespace(text='Synthetic transcript.'))))
        with patch.object(service, '_create_client', return_value=client):
            response = TestClient(app).post('/api/transcribe',
                data={'api_key': 'synthetic-test-value'},
                files={'audio': ('sample.wav', audio.getvalue(), 'audio/wav')})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['transcript'], 'Synthetic transcript.')
        self.assertNotIn('synthetic-test-value', response.text)

    def test_exception_does_not_reach_response(self):
        with patch.object(service, "transcribe", side_effect=RuntimeError("synthetic-secret-must-not-leak")):
            response = TestClient(app).post('/api/transcribe',
                data={'api_key': 'synthetic-test-value'},
                files={'audio': ('sample.wav', b'dummy', 'audio/wav')})
        self.assertEqual(response.status_code, 500)
        self.assertNotIn('synthetic-secret', response.text)
        self.assertNotIn('synthetic-test-value', response.text)

    def test_no_credential_http_route(self):
        paths = {route.path for route in app.routes}
        self.assertEqual({p for p in paths if p.startswith('/api/')}, {'/api/transcribe'})
