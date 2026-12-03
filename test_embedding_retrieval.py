import io
import unittest
from contextlib import redirect_stdout
from types import SimpleNamespace
from unittest.mock import Mock, patch

from embedding_retrieval import make_embedding_ranker
from faq_chatbot import main


class EmbeddingRetrievalTests(unittest.TestCase):
    def setUp(self):
        entries = [
            ("Related?", "Some overlap."),
            ("Unrelated?", "Different topic."),
            ("Best?", "Same topic."),
            ("Opposite?", "Opposite direction."),
        ]
        self.faqs = [
            {
                "question": question,
                "answer": answer,
                "source_url": f"https://example.invalid/{number}",
            }
            for number, (question, answer) in enumerate(entries, start=1)
        ]
        self.faq_vectors = [(50, 50), (0, 2), (2, 0), (-4, 0)]

    def test_ranks_by_cosine_and_encodes_the_faqs_only_once(self):
        embed = Mock(side_effect=[self.faq_vectors, [(3, 0)], [(0, 1)]])
        rank = make_embedding_ranker(self.faqs, embed=embed)

        results = rank("First query")
        self.assertEqual([faq for faq, _ in results], [self.faqs[2], self.faqs[0], self.faqs[1]])
        self.assertAlmostEqual(results[0][1], 1.0)
        self.assertAlmostEqual(results[1][1], 0.70710678)
        self.assertEqual(rank("Second query")[0][0], self.faqs[1])
        self.assertEqual(
            [call.args[0] for call in embed.call_args_list],
            [
                [
                    "Related?\nSome overlap.",
                    "Unrelated?\nDifferent topic.",
                    "Best?\nSame topic.",
                    "Opposite?\nOpposite direction.",
                ],
                ["First query"],
                ["Second query"],
            ],
        )

    def test_ask_passes_ranked_faqs_to_the_existing_answer_flow(self):
        output = io.StringIO()
        model = SimpleNamespace(embed=Mock(side_effect=[self.faq_vectors, [(3, 0)]]))
        faqs_patch = patch("faq_chatbot.load_faqs", return_value=self.faqs)
        model_patch = patch("embedding_retrieval.load_embedding_model", return_value=model)
        answer_patch = patch(
            "faq_chatbot.answer_question", return_value=("An answer.", [self.faqs[2]["source_url"]]),
        )
        with faqs_patch, model_patch, answer_patch as answer, redirect_stdout(output):
            exit_code = main(["ask", "--retrieval", "embedding", "A semantic query"])

        self.assertEqual(exit_code, 0)
        answer.assert_called_once_with("A semantic query", [self.faqs[2], self.faqs[0], self.faqs[1]])
        self.assertEqual(output.getvalue(), "An answer.\nSource: https://example.invalid/3\n")
