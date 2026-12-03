import argparse
import json

from embedding_retrieval import make_embedding_ranker
from faq_chatbot import FAQ_PATH, load_faqs, rank_faqs


EVAL_PATH = FAQ_PATH.with_name("retrieval_eval.json")


def evaluate(faqs, examples, retrieval):
    """Print one ranking method's results and keep out-of-scope cases separate."""
    embedding_ranker = make_embedding_ranker(faqs) if retrieval == "embedding" else None
    print(f"\n{retrieval.title()} retrieval")

    hits_at_1 = 0
    hits_at_3 = 0
    answerable = 0
    out_of_scope = 0
    out_of_scope_with_results = 0

    for number, example in enumerate(examples, start=1):
        question = example["question"]
        expected = example["expected_faq"]
        if embedding_ranker is None:
            results = [(faq, None) for faq in rank_faqs(faqs, question)]
        else:
            results = embedding_ranker(question)
        top_questions = [faq["question"] for faq, _ in results]

        print(f"\n{number}. {question}")
        print(f"  Expected FAQ: {expected if expected is not None else '(out of scope)'}")
        print("  Top results:")
        if not results:
            print("    (none)")
        for rank, (faq, score) in enumerate(results, start=1):
            similarity = f" (cosine {score:.3f})" if score is not None else ""
            print(f"    {rank}. {faq['question']}{similarity}")

        if expected is None:
            out_of_scope += 1
            if results:
                out_of_scope_with_results += 1
                print("  Out of scope: entries returned")
            else:
                print("  Out of scope: no entries returned")
        else:
            answerable += 1
            hit_at_1 = expected in top_questions[:1]
            hit_at_3 = expected in top_questions[:3]
            hits_at_1 += hit_at_1
            hits_at_3 += hit_at_3
            print(f"  Hit@1: {'hit' if hit_at_1 else 'miss'}")
            print(f"  Hit@3: {'hit' if hit_at_3 else 'miss'}")

    print()
    for limit, hits in [(1, hits_at_1), (3, hits_at_3)]:
        if answerable:
            print(f"Hit@{limit}: {hits}/{answerable} ({hits / answerable:.1%})")
        else:
            print(f"Hit@{limit}: n/a (no answerable questions)")
    print(f"Out of scope with results: {out_of_scope_with_results}/{out_of_scope}")


def main():
    parser = argparse.ArgumentParser(description="Evaluate FAQ retrieval offline.")
    parser.add_argument(
        "--retrieval", choices=("keyword", "embedding", "both"), default="keyword",
        help="Ranking method to evaluate (default: keyword).",
    )
    args = parser.parse_args()

    faqs = load_faqs(FAQ_PATH)
    with EVAL_PATH.open(encoding="utf-8") as eval_file:
        examples = json.load(eval_file)

    faq_questions = {faq["question"] for faq in faqs}
    for example in examples:
        expected = example["expected_faq"]
        if expected is not None and expected not in faq_questions:
            raise SystemExit(f"Expected FAQ is missing from {FAQ_PATH.name}: {expected}")

    methods = ("keyword", "embedding") if args.retrieval == "both" else (args.retrieval,)
    try:
        for method in methods:
            evaluate(faqs, examples, method)
    except RuntimeError as error:
        raise SystemExit(str(error)) from error


if __name__ == "__main__":
    main()
