import json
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


def main():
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


if __name__ == "__main__":
    main()
