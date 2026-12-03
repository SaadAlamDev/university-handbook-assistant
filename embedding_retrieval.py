import math


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


def load_embedding_model():
    """Load the model only when embedding retrieval is selected."""
    try:
        from fastembed import TextEmbedding
    except ImportError as error:
        raise RuntimeError(
            "Install embedding support with python3 -m pip install -r requirements-embedding.txt."
        ) from error

    try:
        return TextEmbedding(model_name=MODEL_NAME, threads=2)
    except (OSError, RuntimeError, ValueError) as error:
        raise RuntimeError(
            f"Could not load {MODEL_NAME}. The first run needs internet to download the model."
        ) from error


def cosine_similarity(first, second):
    """Compare vector directions on a scale from -1 to 1."""
    length_product = math.hypot(*first) * math.hypot(*second)
    if length_product == 0:
        return 0.0
    dot_product = sum(float(a) * float(b) for a, b in zip(first, second))
    return dot_product / length_product


def make_embedding_ranker(faqs, embed=None):
    """Encode the FAQs once and return a function that ranks a question."""
    if embed is None:
        embed = load_embedding_model().embed

    faq_texts = [f"{faq['question']}\n{faq['answer']}" for faq in faqs]
    faq_vectors = list(embed(faq_texts))

    def rank(question):
        question_vector, = embed([question])
        results = [
            (faq, cosine_similarity(question_vector, faq_vector))
            for faq, faq_vector in zip(faqs, faq_vectors)
        ]
        results.sort(key=lambda result: result[1], reverse=True)
        return results[:3]

    return rank
