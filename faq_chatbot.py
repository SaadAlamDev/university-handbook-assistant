import argparse
import json
import re
import sys
from pathlib import Path

from embedding_retrieval import make_embedding_ranker
from faq_answer import answer_question
from question_classifier import classify_question


FAQ_PATH = Path(__file__).resolve().parent / "data" / "faqs.json"
STOP_WORDS = set(
    "a an and are as at be by can could did do does for from had has have how i "
    "in is it me my of on or per should that the their them they this to was we "
    "were what when where which who will with would you your".split()
)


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


def meaningful_words(text):
    """Split text into distinct, case-insensitive words without common filler words."""
    return set(re.findall(r"\w+", text.casefold())) - STOP_WORDS


def rank_faqs(faqs, question):
    """Return up to three FAQs, ranked by how many question words they share."""
    question_words = meaningful_words(question)
    scored_faqs = []
    for faq in faqs:
        faq_words = meaningful_words(faq["question"] + " " + faq["answer"])
        score = len(question_words & faq_words)
        if score:
            scored_faqs.append((score, faq))

    scored_faqs.sort(key=lambda match: match[0], reverse=True)
    return [faq for _, faq in scored_faqs[:3]]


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


def run_ask(question, retrieval="keyword"):
    faqs = load_faqs(FAQ_PATH)
    if retrieval == "embedding" and faqs:
        rank = make_embedding_ranker(faqs)
        matches = [faq for faq, _ in rank(question)]
    else:
        matches = rank_faqs(faqs, question)
    if not matches:
        print("No matching FAQs found for that question.")
        return

    answer, urls = answer_question(question, matches)
    print(answer)
    for url in urls:
        print(f"Source: {url}")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Search, classify, or ask university FAQ questions."
    )
    commands = parser.add_subparsers(dest="command")
    classify = commands.add_parser("classify", help="Label a question using Groq.")
    classify.add_argument("question", nargs="+", help="Question to classify.")
    ask = commands.add_parser("ask", help="Answer a question using the local FAQs.")
    ask.add_argument(
        "--retrieval", choices=("keyword", "embedding"), default="keyword",
        help="Method for ranking FAQs (default: keyword).",
    )
    ask.add_argument("question", nargs="+", help="Question to answer.")
    args = parser.parse_args(argv)

    if args.command is None:
        run_keyword_search()
        return 0

    question = " ".join(args.question).strip()
    if not question:
        command_parser = ask if args.command == "ask" else classify
        command_parser.error(f"Please enter a question to {args.command}.")

    try:
        if args.command == "ask":
            run_ask(question, args.retrieval)
        else:
            print(classify_question(question))
    except RuntimeError as error:
        print(error, file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
