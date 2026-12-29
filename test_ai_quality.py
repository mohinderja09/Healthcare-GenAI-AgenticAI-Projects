def calculate_precision_recall(relevant, retrieved, k):
    if k <= 0:
        raise ValueError("K must be positive")

    if not relevant:
        raise ValueError("Relevant documents cannot be empty")

    top_k = retrieved[:k]
    matches = len(set(top_k) & set(relevant))

    precision = matches / k
    recall = matches / len(set(relevant))

    return precision, recall


def test_precision_recall():
    relevant = ["doc1", "doc2", "doc3", "doc4"]
    retrieved = ["doc1", "doc2", "doc5", "doc3", "doc6"]

    precision, recall = calculate_precision_recall(
        relevant, retrieved, 5
    )

    assert precision == 0.60
    assert recall == 0.75


def test_perfect_retrieval():
    relevant = ["doc1", "doc2"]
    retrieved = ["doc1", "doc2"]

    precision, recall = calculate_precision_recall(
        relevant, retrieved, 2
    )

    assert precision == 1.0
    assert recall == 1.0


def test_no_relevant_results():
    relevant = ["doc1", "doc2"]
    retrieved = ["doc3", "doc4"]

    precision, recall = calculate_precision_recall(
        relevant, retrieved, 2
    )

    assert precision == 0.0
    assert recall == 0.0
