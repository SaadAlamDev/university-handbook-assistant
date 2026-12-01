import io
import json
import os
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from faq_chatbot import main, rank_faqs


def make_faq(question, answer, path):
    return {
        "question": question,
        "answer": answer,
        "source_url": f"https://example.invalid/{path}",
    }


class RetrievalTests(unittest.TestCase):
    def test_ranks_distinct_matches_in_questions_and_answers_and_caps_results(self):
        repeated = make_faq("Fees", "Fees, fees, fees.", "fees")
        strongest = make_faq("How are fees set?", "Fees are charged per credit.", "credit")
        substring = make_faq("When is tours week?", "We give feedback.", "tours")
        hours = make_faq("When can I visit?", "Office hours are posted online.", "hours")
        late_tie = make_faq("Can I use my credit?", "Yes.", "late")
        faqs = [repeated, substring, strongest, hours, late_tie]

        self.assertEqual(
            rank_faqs(faqs, "  What are the FEES, credit and hours?  "),
            [strongest, repeated, hours],
        )
        self.assertEqual(rank_faqs(faqs, "Where is the feedback?"), [substring])
        self.assertEqual(rank_faqs([substring], "When is the tour?"), [])


class AskTests(unittest.TestCase):
    question = "What is the fee per credit hour?"
    application = make_faq("How do I apply?", "Pay the application fee.", "apply")
    fee = make_faq("What is the fee per credit hour?", "Rs 12,000 per credit hour.", "fee")

    def setUp(self):
        self.sdk = SimpleNamespace(Groq=MagicMock(), APIError=RuntimeError)
        client = self.sdk.Groq.return_value.__enter__.return_value
        self.create_completion = client.chat.completions.create
        sdk_patch = patch.dict(sys.modules, {"groq": self.sdk})
        faqs_patch = patch("faq_chatbot.load_faqs", return_value=[self.application, self.fee])
        self.addCleanup(sdk_patch.stop)
        self.addCleanup(faqs_patch.stop)
        sdk_patch.start()
        faqs_patch.start()

    def run_ask(self, question, api_key="test-key"):
        stdout = io.StringIO()
        stderr = io.StringIO()
        env_patch = patch.dict(os.environ, {"GROQ_API_KEY": api_key})
        with env_patch, redirect_stdout(stdout), redirect_stderr(stderr):
            exit_code = main(["ask", question])
        return exit_code, stdout.getvalue(), stderr.getvalue()

    def set_model_response(self, answer, source_ids):
        message = SimpleNamespace(
            content=json.dumps({"answer": answer, "source_ids": source_ids})
        )
        self.create_completion.return_value = SimpleNamespace(
            choices=[SimpleNamespace(message=message)]
        )

    def test_sends_ranked_context_and_prints_locally_resolved_source(self):
        self.set_model_response("Rs 12,000 per credit hour.", ["FAQ1"])

        self.assertEqual(
            self.run_ask(self.question),
            (0, "Rs 12,000 per credit hour.\nSource: https://example.invalid/fee\n", ""),
        )
        self.create_completion.assert_called_once()
        request = self.create_completion.call_args.kwargs
        self.assertEqual(request["response_format"], {"type": "json_object"})
        self.assertEqual(
            json.loads(request["messages"][1]["content"]),
            {
                "question": self.question,
                "faqs": [
                    {
                        "id": "FAQ1",
                        "question": self.fee["question"],
                        "answer": self.fee["answer"],
                    },
                    {
                        "id": "FAQ2",
                        "question": self.application["question"],
                        "answer": self.application["answer"],
                    },
                ],
            },
        )

    def test_rejects_unknown_source_without_printing_a_partial_answer(self):
        self.set_model_response("An answer with an invalid citation.", ["FAQ1", "FAQ99"])

        exit_code, stdout, stderr = self.run_ask(self.question)

        self.assertEqual((exit_code, stdout), (1, ""))
        self.assertIn("A source ID does not match a retrieved FAQ", stderr)

    def test_reports_insufficient_context_when_no_sources_are_cited(self):
        self.set_model_response("The retrieved FAQs do not contain the answer.", [])

        self.assertEqual(
            self.run_ask("Can I pay the fee in installments?"),
            (0, "The retrieved FAQs do not contain the answer.\n", ""),
        )
        self.create_completion.assert_called_once()

    def test_skips_groq_when_no_faq_matches(self):
        self.assertEqual(
            self.run_ask("Where is the observatory?", api_key=""),
            (0, "No matching FAQs found for that question.\n", ""),
        )
        self.sdk.Groq.assert_not_called()
        self.create_completion.assert_not_called()
