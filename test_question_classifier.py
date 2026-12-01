import io
import os
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from faq_chatbot import main
from question_classifier import SYSTEM_PROMPT


class FakeAPIError(Exception):
    pass


class ClassifierTests(unittest.TestCase):
    question = "What is the fee per credit hour?"

    def setUp(self):
        self.sdk = SimpleNamespace(Groq=MagicMock(), APIError=FakeAPIError)
        client = self.sdk.Groq.return_value.__enter__.return_value
        self.create_completion = client.chat.completions.create
        sdk_patch = patch.dict(sys.modules, {"groq": self.sdk})
        env_patch = patch.dict(os.environ, {"GROQ_API_KEY": "test-key"})
        self.addCleanup(sdk_patch.stop)
        self.addCleanup(env_patch.stop)
        sdk_patch.start()
        env_patch.start()

    def run_classifier(self):
        stdout = io.StringIO()
        stderr = io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            exit_code = main(["classify", self.question])
        return exit_code, stdout.getvalue(), stderr.getvalue()

    def set_model_response(self, content):
        message = SimpleNamespace(content=content)
        self.create_completion.return_value = SimpleNamespace(
            choices=[SimpleNamespace(message=message)]
        )

    def test_prints_valid_category(self):
        self.set_model_response('{"category": "fees"}')

        self.assertEqual(self.run_classifier(), (0, "fees\n", ""))
        self.sdk.Groq.assert_called_once_with(api_key="test-key", timeout=15.0)
        self.create_completion.assert_called_once_with(
            model="openai/gpt-oss-20b",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": self.question},
            ],
            response_format={"type": "json_object"},
        )

    def test_rejects_invalid_model_response(self):
        for content in (
            None,
            "fees",
            '["fees"]',
            "{}",
            '{"category": ["fees"]}',
            '{"category": "campus_housing"}',
            '{"category": "fees", "extra": true}',
        ):
            with self.subTest(content=content):
                self.set_model_response(content)
                exit_code, stdout, stderr = self.run_classifier()
                self.assertEqual(exit_code, 1)
                self.assertEqual(stdout, "")
                self.assertIn("Invalid Groq response", stderr)

    def test_reports_provider_failure(self):
        self.create_completion.side_effect = FakeAPIError("provider unavailable")

        exit_code, stdout, stderr = self.run_classifier()

        self.assertEqual(exit_code, 1)
        self.assertEqual(stdout, "")
        self.assertIn("Groq API request failed", stderr)

    def test_reports_missing_key_before_calling_provider(self):
        os.environ.pop("GROQ_API_KEY")

        exit_code, stdout, stderr = self.run_classifier()

        self.assertEqual(exit_code, 1)
        self.assertEqual(stdout, "")
        self.assertIn("Set the GROQ_API_KEY environment variable", stderr)
        self.sdk.Groq.assert_not_called()


if __name__ == "__main__":
    unittest.main()
