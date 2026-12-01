# Evaluation Metrics for a Decision Tree

## The question: how can we understand a model's predictions?

In the previous lesson, we compared decision trees using their accuracy on training and test data. Accuracy tells us how many predictions were correct overall. It does not show what kinds of mistakes the model made.

This lesson checks how well the shallow tree predicts examples it did not learn from. We compare its predictions with the correct answers, then use a confusion matrix, precision, recall, and F1 to describe the results.

## The Python tools

Scikit-learn provides functions for calculating classification metrics. The `sklearn.metrics` module includes functions for accuracy, confusion matrices, precision, recall, and F1.

The script uses `DecisionTreeClassifier` to make predictions, just as the overfitting lesson does. It uses `logging` to show the results.

## Actual labels and predicted labels

The dataset is split into training examples and test examples. The tree learns from the training examples. The test examples are set aside until after training, so we can compare the tree's predictions with their known answers.

For each test example, we have:

- The **actual label**: the known class, stored in `y_test`.
- The **predicted label**: the class the tree predicts, stored in `predictions`.

The script creates the same two-moon dataset and train/test split as the previous lesson:

```python
features, labels = make_moons(n_samples=1000, noise=0.3, random_state=42)
X_train, X_test, y_train, y_test = train_test_split(
    features, labels, test_size=0.3, random_state=42
)
```

The tree is trained on `X_train` and `y_train`. It predicts labels for `X_test`, the examples it did not use during training:

```python
tree = DecisionTreeClassifier(max_depth=1, random_state=42)
tree.fit(X_train, y_train)
predictions = tree.predict(X_test)
```

Here, `0` and `1` identify the two crescent-shaped classes in the artificial dataset. Class `1` is the class used for the precision, recall, and F1 calculations. The number `1` is just a label; it does not mean “better” or “positive” in an everyday sense.

## Start with the confusion matrix

A confusion matrix counts how the actual and predicted labels match. With labels ordered as `[0, 1]`, the rows are actual classes and the columns are predicted classes:

```python
confusion_matrix(y_test, predictions, labels=[0, 1])
```

One run produces:

```text
[[138  18]
 [ 44 100]]
```

Read the matrix by matching each row and column:

|  | Predicted class 0 | Predicted class 1 |
| --- | ---: | ---: |
| Actual class 0 | 138 true negatives (TN) | 18 false positives (FP) |
| Actual class 1 | 44 false negatives (FN) | 100 true positives (TP) |

A **true positive** is a class `1` example correctly predicted as class `1`. A **false positive** is a class `0` example incorrectly predicted as class `1`. A **true negative** is a class `0` example correctly predicted as class `0`. A **false negative** is a class `1` example incorrectly predicted as class `0`.

The confusion matrix is a table of counts, not one summary score. It lets us see which classes the model mixed up.

## The four evaluation measures

The four measures in focus are the confusion matrix, precision, recall, and F1. Accuracy is also included because it is the score used in the previous lesson.

### Confusion matrix

The confusion matrix compares actual classes with predicted classes and counts each result. In this example, the rows are actual classes and the columns are predicted classes. The diagonal shows correct predictions; the other cells show mistakes.

### Precision

Precision answers: **When the tree predicts class `1`, how often is it right?** There are 118 predictions of class `1`; 100 of them are correct:

```text
100 / (100 + 18) = 84.7%
```

### Recall

Recall answers: **Of the actual class `1` examples, how many did the tree find?** There are 144 actual class `1` examples; the tree correctly predicts 100 of them:

```text
100 / (100 + 44) = 69.4%
```

### F1

F1 combines precision and recall into one score. It uses their harmonic mean, so a lower precision or recall pulls the F1 score down:

```text
F1 = 2 * precision * recall / (precision + recall)
```

For this tree, F1 is 76.3%. It is not the ordinary average of precision and recall.

### Connecting these metrics to LLM tasks

These metrics also apply when an LLM system makes a binary decision, such as whether content should be flagged by a moderation system or whether a passage is relevant to a search query. First define which outcome counts as the positive class.

For document retrieval, treat a relevant passage as positive and a passage returned by the system as a positive prediction. **Precision** asks: of the passages returned, what fraction are relevant? **Recall** asks: of all relevant passages, what fraction were returned? F1 summarizes the balance between those two goals.

For moderation, if the positive class is content that violates a policy, a false positive is allowed content that gets flagged, while a false negative is violating content that is missed. For hallucination detection, if the positive class is a hallucinated claim, a false positive is a claim flagged as hallucinated when it is not, and a false negative is a hallucination the system fails to flag. The positive class and consequences of each mistake depend on the task; metrics do not decide by themselves which trade-off is acceptable.

## Accuracy: a familiar comparison

Accuracy answers: **What fraction of all predictions were correct?** The tree got 238 of the 300 test examples right: 138 from class `0` and 100 from class `1`.

```text
(138 + 100) / 300 = 79.3%
```

The script calculates these scores by comparing the same actual and predicted labels:

```python
accuracy_score(y_test, predictions)
precision_score(y_test, predictions, pos_label=1)
recall_score(y_test, predictions, pos_label=1)
f1_score(y_test, predictions, pos_label=1)
```

## Are these results good or bad?

**The results are mixed; the scores alone do not tell us whether this tree is good or bad for every task.**

The tree is more reliable when it predicts class `1` than it is at finding all examples of class `1`: precision is 84.7%, while recall is 69.4%. It correctly identifies 100 of the 144 actual class `1` examples, but misses 44. It also predicts class `1` for 18 examples that are actually class `0`. The F1 score of 76.3% combines precision and recall into one summary.

Whether those mistakes are acceptable depends on the task. To judge this tree, we would need to know which mistakes matter most and compare its results with a suitable baseline or another model. These scores come from one generated dataset and one test split, so they are not a universal quality rating.

## What this example shows and does not show

The example shows how the confusion matrix makes the tree's classification mistakes visible. Accuracy describes correctness across both classes. Precision, recall, and F1 describe different aspects of the tree's predictions for class `1`.

These are results for one tree, one generated dataset, and one train/test split. They do not prove that this tree will get the same scores on other data, or that one score is always the most important. Which score matters depends on the task.

The unit test in [`test_model_evaluation_metrics_demo.py`](../../tests/test_model_evaluation_metrics_demo.py) checks that the metric function returns the expected confusion matrix and scores for a small, fixed set of actual and predicted labels. It checks the calculation, not a rule about all classifiers.

## Try another setting

From the repository root, run the script:

```bash
.venv/bin/python justpython/model_evaluation_metrics_demo.py
```

Record the confusion matrix and four scores. Then change `max_depth=1` to `max_depth=3` in the script and run it again. Did accuracy change? Did precision, recall, and F1 change in the same way? Use the confusion matrix to see which kinds of predictions changed.

## References

1. [Scikit-learn documentation: model evaluation](https://scikit-learn.org/stable/modules/model_evaluation.html)
2. [Scikit-learn documentation: `confusion_matrix`](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.confusion_matrix.html)
3. [Scikit-learn documentation: `accuracy_score`](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.accuracy_score.html)
4. [Scikit-learn documentation: `precision_score`](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.precision_score.html)
5. [Scikit-learn documentation: `recall_score`](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.recall_score.html)
6. [Scikit-learn documentation: `f1_score`](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.f1_score.html)
7. [Project script: `model_evaluation_metrics_demo.py`](../../model_evaluation_metrics_demo.py)
8. [Project unit test: `test_model_evaluation_metrics_demo.py`](../../tests/test_model_evaluation_metrics_demo.py)
