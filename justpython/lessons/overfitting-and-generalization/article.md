# Overfitting and Generalization with Decision Trees

## The question: how can we tell if a model works on new examples?

A model is trained using examples with known answers. After training, we want to know whether it can also make good predictions for examples it has not seen.

The [demo script](../../overfitting_demo.py) compares two decision trees. One can ask one question, or make one split. The other can keep adding questions to fit the training examples more closely.

## The Python tools

Scikit-learn is a Python library with ready-to-use tools for machine learning. In this example, it supplies the sample data, splits it into training and test sets, and provides the decision tree models. The library is called `scikit-learn`, but its Python imports use the name `sklearn`.

## Training data and test data

The script creates a synthetic dataset with two classes:

```python
X, y = make_moons(n_samples=1000, noise=0.3, random_state=42)
```

`make_moons` creates points arranged in two interleaving crescent shapes, like two moons. Each point has two coordinates in `X`, and `y` says which crescent it belongs to. These are artificial coordinates, not measurements of real things such as fruit or vegetables. `n_samples=1000` creates 1,000 points. `noise=0.3` adds random variation to their positions, so the classes are not perfectly separated. `random_state=42` sets a seed so the example is repeatable.

Scikit-learn creates this dataset locally. There is no file to download.

The script separates the examples into training and test sets:

```python
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.3, random_state=42
)
```

The model learns from the training set. The test set is held back so we can check how well the model predicts examples it did not learn from. Here, 70 percent of the data is used for training and 30 percent for testing.

## Compare two decision trees

A decision tree makes predictions by asking a series of questions about the data. In this script, `max_depth` controls how many levels of questions the tree can use:

```python
shallow_tree = DecisionTreeClassifier(max_depth=1, random_state=42)
unrestricted_tree = DecisionTreeClassifier(max_depth=None, random_state=42)
```

The shallow tree can make one split. `None` means there is no configured maximum depth, so the unrestricted tree can make more splits and fit the training examples more closely.

Both trees are trained on the same training data:

```python
shallow_tree.fit(X_train, y_train)
unrestricted_tree.fit(X_train, y_train)
```

The script then uses each tree's `score` method to measure accuracy. Accuracy is the fraction of examples for which the predicted class matches the correct class.

## Read the results

One run produced:

| Tree | Training accuracy | Test accuracy | Gap |
| --- | ---: | ---: | ---: |
| Shallow | 80% | 79% | 1 percentage point |
| Unrestricted | 100% | 89% | 11 percentage points |

The table compares both trees on the same training and test sets. To look for overfitting, compare the training accuracy with the test accuracy within each row. The gap is the training accuracy minus the test accuracy. Comparing the shallow and unrestricted rows shows how allowing a tree to grow changes that gap.

The unrestricted tree got every training example right, but its accuracy on the test examples was lower. Its training and test scores differ by 11 percentage points. The shallow tree's scores differ by only 1 point.

That larger gap is evidence of **overfitting**: the unrestricted tree fits the training examples especially well, but does not perform as well on examples it has not seen.

**Generalization** means how well a model predicts examples it did not train on. The test score estimates that performance for new examples from a similar source. In this run, the unrestricted tree's test accuracy was 89 percent.

Notice that the unrestricted tree still had a higher test score than the shallow tree: 89 percent compared with 79 percent. Overfitting does not always mean that a model performs worse than a simpler model. Here, it means the unrestricted tree's performance drops more between training and test data.

## What this example shows and does not show

The script demonstrates the difference between training performance and performance on held-back examples. It does not prove that unrestricted trees always overfit or that shallow trees always generalize better. The result depends on the data, the model, and the particular split.

Use validation data to choose between models or settings. Cross-validation repeats this comparison across several different training and validation splits, then combines the results. After choosing a model, use a separate test set for one final estimate of how well it performs on new examples. Do not use the test score to choose settings.

The unit test in [`test_overfitting_demo.py`](../../tests/test_overfitting_demo.py) checks that the unrestricted tree has a larger training-to-test gap for this fixed example. It checks this demonstration's behavior, not a rule that applies to every dataset.

## Picture the trees

This simplified picture shows the difference in tree depth. It is not the exact tree produced by the script:

```text
Shallow:
    [question]
    /        \
[class]    [class]

Unrestricted:
    [question]
    /        \
[question] [question]
   ...        ...
```

The shallow tree stops after one question. The unrestricted tree can continue asking questions.

## Try another setting

From the repository root, run the script:

```bash
.venv/bin/python justpython/overfitting_demo.py
```

Record the training and test accuracy for both trees in a table. Then change `max_depth=1` to `max_depth=3` for the shallow tree and run the script again. Add the new scores to your table. Did the shallow tree's training score rise? Did its training-to-test gap change?

## References

1. [Scikit-learn documentation: `DecisionTreeClassifier`](https://scikit-learn.org/stable/modules/generated/sklearn.tree.DecisionTreeClassifier.html)
2. [Scikit-learn documentation: `make_moons`](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.make_moons.html)
3. [Scikit-learn documentation: `train_test_split`](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.train_test_split.html)
4. [Project script: `overfitting_demo.py`](../../overfitting_demo.py)
5. [Project unit test: `test_overfitting_demo.py`](../../tests/test_overfitting_demo.py)
