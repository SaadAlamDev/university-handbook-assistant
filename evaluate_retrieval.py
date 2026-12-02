import json

from faq_chatbot import FAQ_PATH, load_faqs, rank_faqs


EVAL_PATH = FAQ_PATH.with_name("retrieval_eval.json")


def main():
    faqs = load_faqs(FAQ_PATH)
    with EVAL_PATH.open(encoding="utf-8") as eval_file:
        examples = json.load(eval_file)

    faq_questions = {faq["question"] for faq in faqs}
    for example in examples:
        expected = example["expected_faq"]
        if expected is not None and expected not in faq_questions:
            raise SystemExit(f"Expected FAQ is missing from {FAQ_PATH.name}: {expected}")

    hits = 0
    answerable = 0
    out_of_scope = 0
    out_of_scope_with_results = 0

    for number, example in enumerate(examples, start=1):
        question = example["question"]
        expected = example["expected_faq"]
        top_results = [faq["question"] for faq in rank_faqs(faqs, question)[:3]]

        print(f"\n{number}. {question}")
        print(f"  Expected FAQ: {expected if expected is not None else '(out of scope)'}")
        print("  Top results:")
        if not top_results:
            print("    (none)")
        for rank, result in enumerate(top_results, start=1):
            print(f"    {rank}. {result}")

        if expected is None:
            out_of_scope += 1
            if top_results:
                out_of_scope_with_results += 1
                print("  Out of scope: entries returned")
            else:
                print("  Out of scope: no entries returned")
        else:
            answerable += 1
            if expected in top_results:
                hits += 1
                print("  Hit@3: hit")
            else:
                print("  Hit@3: miss")

    print()
    if answerable:
        print(f"Hit@3: {hits}/{answerable} ({hits / answerable:.1%})")
    else:
        print("Hit@3: n/a (no answerable questions)")
    print(f"Out of scope with results: {out_of_scope_with_results}/{out_of_scope}")


if __name__ == "__main__":
    main()
