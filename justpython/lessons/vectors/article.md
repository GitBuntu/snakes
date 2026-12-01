# From Text to Vectors: Exploring Semantic Search with Cosine Similarity

## The question: How can a computer find relevant text?

Suppose someone searches for the following question:

```text
How can information be stored and searched efficiently using numerical representations?
```

Traditional keyword search looks for matching words. It can miss relevant text that uses different wording. Semantic search compares learned representations of meaning.

The example script contains this passage:

```text
Vector databases store embeddings and retrieve items whose vectors are similar to a search query.
```

This passage does not repeat the query's wording. It expresses a closely related idea. The embedding model ranks it highest for the example query.

## What is an embedding?

An embedding is a list of numbers that represents a piece of text as coordinates in a learned vector space:

```python
[0.21, -0.44, 0.08, 0.12, ...]
```

The model used in this project produces a 384-number vector for each passage and query. The dimensions usually do not have simple human-readable meanings such as “database” or “Python.” Meaning emerges from patterns across the complete vector.

An embedding is a learned representation of text for comparison. It does not prove that the model understands the text.

## The model used

This project uses [`sentence-transformers/all-MiniLM-L6-v2`](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2), an embedding model built from Transformer technology. It is not a chatbot and does not generate answers.

The project downloads the model into the local directory:

```text
~/models/all-MiniLM-L6-v2
```

The script loads that directory explicitly and does not download the model automatically:

```python
model = SentenceTransformer(
    str(MODEL_PATH),
    local_files_only=True,
)
```

The model's repository revision and generated files can affect numerical scores. This example was produced with NumPy 2.5.5, sentence-transformers 6.3.0, Transformers 5.24.1, and PyTorch 2.15.0. Other versions or model revisions may produce different scores.

Treat the score in this article as an example output, not a stable expected value.

Setup and download instructions are in [the vectors lesson](./vectors.md).

## Turn the query and passages into vectors

The script encodes all passages once:

```python
passage_vectors = model.encode(
    PASSAGES,
    convert_to_numpy=True,
    show_progress_bar=False,
)
```

It separately encodes the user's query:

```python
query_vector = model.encode(
    query,
    convert_to_numpy=True,
    show_progress_bar=False,
)
```

Both sets of text must be encoded with the same model. The query and passages are then represented in compatible 384-dimensional spaces.

## How cosine similarity compares vectors

Cosine similarity measures the angle between two vectors:

```text
cosine_similarity(a, b) = dot(a, b) / (magnitude(a) * magnitude(b))
```

The formula has two parts:

1. `dot(a, b)` combines corresponding values from both vectors.
2. `magnitude(a)` and `magnitude(b)` normalize the result.

For two nonzero vectors, cosine similarity ranges from `-1` to `1`. Floating-point calculations may produce a value very slightly outside that range.

When cosine similarity is `1`, the vectors point in the same direction. When it is `0`, they are orthogonal; a value of `-1` indicates opposite directions.

A score of zero means that the vectors are orthogonal. It does not prove that the texts are unrelated. A negative score indicates opposing directions in the embedding space, not necessarily an opposite meaning.

Cosine similarity compares direction, not vector length. It is not a probability or percentage. The score depends on the model and the texts.

[`vectors.py`](../../vectors.py) calculates the dot product and vector magnitudes with NumPy:

```python
magnitude_first = np.linalg.norm(first)
magnitude_second = np.linalg.norm(second)

return float(
    np.dot(first, second)
    / (magnitude_first * magnitude_second)
)
```

The function rejects mismatched dimensions, empty vectors, and zero vectors.

## Rank the passages

The script calculates a cosine score for each passage:

```python
ranked = [
    (cosine_similarity(query_vector, passage_vector), passage)
    for passage_vector, passage in zip(passage_vectors, passages)
]
```

It then sorts the scores from highest to lowest and keeps the requested number:

```python
ranked.sort(key=lambda result: result[0], reverse=True)
return ranked[:top_k]
```

For the query used here, one run produced:

| Rank | Score | Passage |
| ---: | ---: | --- |
| 1 | 0.528 | Vector databases store embeddings and retrieve items whose vectors are similar to a search query. |
| 2 | 0.474 | An embedding model converts text into a list of numbers that represents aspects of its meaning. |
| 3 | 0.408 | Semantic search finds passages by comparing vector embeddings instead of relying only on exact word matches. |

This output came from one run using the local copy of [the model](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) and the fixed passage list.

The unit tests in [`test_vectors.py`](../../tests/test_vectors.py) check the mechanical parts of this example. They verify that identical vectors receive a similarity of `1.0`, orthogonal vectors receive `0.0`, invalid dimensions and zero vectors are rejected, and passage ranking returns the best matches in the correct order. These tests confirm the implementation; they do not establish that a model result is correct or truthful.

## What the Python script does and doesn't do

The script performs in-memory retrieval from the hard-coded `PASSAGES` list:

1. Loads a local embedding model.
2. Encodes the query and passages.
3. Calculates cosine similarity.
4. Sorts the passages by similarity.
5. Prints the closest results.

It does not search a larger collection of documents or a vector database, generate an answer, or verify factual accuracy. It is a candidate retrieval example, not a complete search system.

It is not retrieval-augmented generation. RAG gives retrieved passages to a language model. This script stops after ranking.

## Lessons and limitations

This project shows the flow from text to numerical representation to ranked candidates:

```text
query -> embedding -> cosine scores -> ranked passages
```

Its limitations include these considerations:

1. Similarity does not guarantee correctness.
2. A close result can still be irrelevant.
3. Embeddings can miss domain-specific terminology.
4. Large passage collections may need approximate vector indexes or persistent vector databases. Exact in-memory search can remain practical depending on the number of passages, available memory, response-time needs, and how often the data changes.
5. The model, model revision, and text domain influence every ranking.

Cosine similarity is simple, but embeddings determine whether it compares useful representations.

## Try another query

Try a query about a different topic.

```text
How can Python avoid dependency conflicts between projects?
```

Before running it, look through `PASSAGES` in [the script](../../vectors.py). Which passage do you expect to rank first? Run the query and read the top result. Would you give that passage to someone trying to solve a dependency conflict? Which words in it support your judgment?

Try the same exercise with these two queries.

```text
How do models represent the meaning of words and sentences?
```

```text
How are embeddings stored and queried for similar items?
```

Then add more passages and observe how the ranking changes.

Include closely related, weakly related, and unrelated passages. The ranking shows candidate selection. It does not show whether the retrieved text is truthful or sufficient.

## References

1. [3Blue1Brown, “GPT: Transformers, Chapter 5”](https://www.3blue1brown.com/lessons/gpt)
2. [Hugging Face model card: `sentence-transformers/all-MiniLM-L6-v2`](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2)
3. [NumPy documentation: `numpy.dot`](https://numpy.org/doc/stable/reference/generated/numpy.dot.html)
4. [NumPy documentation: `numpy.linalg.norm`](https://numpy.org/doc/stable/reference/generated/numpy.linalg.norm.html)
5. [Project implementation: `vectors.py`](../../vectors.py)
6. [Project setup: `vectors.md`](./vectors.md)
