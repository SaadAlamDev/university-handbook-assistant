import argparse
import json
import sys
from pathlib import Path


FAQ_PATH = Path(__file__).resolve().parent / "data" / "faqs.json"


def load_faqs(file_path):
    """Read the JSON file and return its list of FAQs."""
    with file_path.open(encoding="utf-8") as faq_file:
        return json.load(faq_file)


def search_faqs(faqs, keyword):
    """Return FAQs whose question or answer contains the keyword."""
    search_term = keyword.strip().casefold()
    if not search_term:
        return []

    matches = []
    for faq in faqs:
        question = faq["question"].casefold()
        answer = faq["answer"].casefold()
        if search_term in question or search_term in answer:
            matches.append(faq)
    return matches


def run_keyword_search():
    faqs = load_faqs(FAQ_PATH)
    keyword = input("Enter a keyword: ").strip()
    if not keyword:
        print("Please enter a keyword to search the FAQs.")
        return

    matches = search_faqs(faqs, keyword)
    if not matches:
        print("No FAQs matched your keyword.")
        return

    for faq in matches:
        print()
        print(f"Q: {faq['question']}")
        print(f"A: {faq['answer']}")
        print(f"Source: {faq['source_url']}")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Search or classify university FAQ questions."
    )
    commands = parser.add_subparsers(dest="command")
    classify = commands.add_parser("classify", help="Label a question using Groq.")
    classify.add_argument("question", nargs="+", help="Question to classify.")
    args = parser.parse_args(argv)

    if args.command is None:
        run_keyword_search()
        return 0

    question = " ".join(args.question).strip()
    if not question:
        classify.error("Please enter a question to classify.")

    from question_classifier import classify_question

    try:
        category = classify_question(question)
    except RuntimeError as error:
        print(error, file=sys.stderr)
        return 1

    print(category)
    return 0


if __name__ == "__main__":
    sys.exit(main())
