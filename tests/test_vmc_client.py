import io
import unittest
from unittest.mock import ANY, call, patch
import wave

import numpy as np

from services.avatar.vmc_client import VMCClient


def _pcm16_wav(samples: np.ndarray, sample_rate: int = 16000) -> bytes:
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        wav_file.writeframes(samples.astype(np.int16).tobytes())
    return buffer.getvalue()


class VMCClientTests(unittest.TestCase):
    @patch("services.avatar.vmc_client.SimpleUDPClient")
    def test_blendshapes_use_the_vmc_apply_message(self, mock_transport):
        client = VMCClient(host="127.0.0.1", port=39539)

        client._send_blendshapes({"A": 1.5, "Joy": -1.0})

        mock_transport.return_value.send_message.assert_has_calls(
            [
                call("/VMC/Ext/Blend/Val", ["A", 1.0]),
                call("/VMC/Ext/Blend/Val", ["Joy", 0.0]),
                call("/VMC/Ext/Blend/Apply", []),
            ]
        )

    @patch("services.avatar.vmc_client.SimpleUDPClient")
    def test_llm_emotion_selects_a_vrm_expression(self, mock_transport):
        client = VMCClient()

        self.assertEqual(client.set_emotion("fun"), "fun")
        self.assertEqual(client.expression, "Fun")
        self.assertEqual(client.set_emotion("not-a-real-emotion"), "neutral")
        self.assertIsNone(client.expression)

    @patch("services.avatar.vmc_client.SimpleUDPClient")
    def test_talking_frame_includes_mouth_expression_and_motion(self, mock_transport):
        client = VMCClient(talk_motion=True, talk_motion_strength=0.025)
        client.set_emotion("joy")

        client._send_talking_frame(0.6, phase=1.0)

        mock_transport.return_value.send_message.assert_has_calls(
            [
                call("/VMC/Ext/Blend/Val", ["A", 0.6]),
                call("/VMC/Ext/Blend/Val", ["Joy", 0.2]),
                call("/VMC/Ext/Blend/Apply", []),
                call("/VMC/Ext/Root/Pos", ANY),
            ]
        )
        motion_call = next(
            sent
            for sent in mock_transport.return_value.send_message.call_args_list
            if sent.args[0] == "/VMC/Ext/Root/Pos"
        )
        motion = motion_call.args[1]
        self.assertEqual(motion[0], "root")
        self.assertEqual(motion[1], 0.0)
        self.assertGreater(motion[2], 0.0)
        self.assertLess(motion[2], 0.025)

    def test_mouth_frames_follow_audio_and_close_during_silence(self):
        silence = np.zeros(1600, dtype=np.int16)
        voice = np.full(1600, 10000, dtype=np.int16)
        frames = VMCClient._mouth_frames_from_wav(_pcm16_wav(np.concatenate((silence, voice, silence))))

        self.assertGreater(len(frames), 2)
        self.assertEqual(frames[0], 0.0)
        self.assertGreater(max(frames), 0.0)
        self.assertEqual(frames[-1], 0.0)


if __name__ == "__main__":
    unittest.main()
