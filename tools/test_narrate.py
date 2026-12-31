#!/usr/bin/env python3
"""Tests tools/narrate.py against a made-up ElevenLabs answer: no network, no key, no cost. Needs ffmpeg."""
import base64, contextlib, io, json, os, pathlib, subprocess, sys, tempfile, unittest
from unittest import mock

import narrate


def answer(text, audio):
    n = len(text)
    return {"audio_base64": base64.b64encode(audio).decode(), "alignment": {
        "characters": list(text),
        "character_start_times_seconds": [i * 0.05 for i in range(n)],
        "character_end_times_seconds": [(i + 1) * 0.05 for i in range(n)]}}


class Narrate(unittest.TestCase):
    def test_words(self):
        said = narrate.spoken(answer("[calm] One ... two,[sighs]three", b"")["alignment"])
        self.assertEqual([w[0] for w in said], ["One", "two,", "three"])
        self.assertAlmostEqual(said[0][1], 0.35)
        self.assertAlmostEqual(said[0][2], 0.5)

    def test_generate_once_retake_and_import(self):
        audio = subprocess.check_output(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=d=2", "-f", "mp3", "-"])
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d) / "voice"
            out.mkdir()
            script = {"voice": "v1", "clips": [{"id": "a", "text": "Hello there."}, {"id": "b", "text": "[calm] Bye."}]}
            (out / "script.json").write_text(json.dumps(script))
            asked = []

            def urlopen(ask, timeout):
                self.assertEqual(ask.full_url, narrate.API + "/v1/with-timestamps?output_format=mp3_44100_128")
                self.assertEqual(ask.get_header("Xi-api-key"), "test-key")
                body = json.loads(ask.data)
                self.assertEqual(body["model_id"], "eleven_v4")
                asked.append(body["text"])
                reply = io.BytesIO(json.dumps(answer(body["text"], audio)).encode())
                reply.headers = {}
                return reply

            def run(*args):
                with mock.patch.object(sys, "argv", ["narrate", str(out), *args]), \
                     mock.patch.dict(os.environ, {"ELEVENLABS_API_KEY": "test-key"}), \
                     mock.patch("urllib.request.urlopen", urlopen), contextlib.redirect_stdout(io.StringIO()):
                    try:
                        narrate.main()
                    except SystemExit as e:
                        self.assertIn(e.code, (0, None))

            run()
            self.assertEqual(asked, [])  # nothing is bought without --pay
            run("--pay")
            self.assertEqual(asked, ["Hello there.", "[calm] Bye."])
            run("--pay")
            self.assertEqual(len(asked), 2)  # nothing changed, nothing bought
            script["clips"][0]["text"] = "Hello again."
            (out / "script.json").write_text(json.dumps(script))
            run("--pay")
            run("--pay", "--only", "b")
            self.assertEqual(asked[2:], ["Hello again.", "[calm] Bye."])
            clips = json.loads((out / "voice.json").read_text())["clips"]
            self.assertEqual([[w["text"] for w in c["words"]] for c in clips], [["Hello", "again."], ["Bye."]])
            self.assertEqual(clips[1]["words"][0]["from"], 350_000_000)
            self.assertAlmostEqual(clips[0]["nanos"] / 1e9, 2.0, delta=0.1)
            self.assertTrue((out / "takes/a.1.mp3").exists() and (out / "takes/a.2.mp3").exists())
            self.assertNotIn("test-key", "".join(p.read_text() for p in out.rglob("*.json")))


if __name__ == "__main__":
    unittest.main()
