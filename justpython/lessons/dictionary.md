# Machine Learning Dictionary

Short, interview-ready explanations of common machine-learning terms.

## Attention

Attention lets a model weigh how relevant different tokens are to one another when processing a sequence. In self-attention, queries and keys determine attention scores, and those scores weight the values.

## Anomaly detection

Anomaly detection identifies observations that are unusual compared with most of the available data. These unusual observations are called anomalies or outliers.

## Backpropagation

Backpropagation calculates how each trainable parameter contributes to a model's loss. It works backward through the network using the chain rule to calculate gradients. An optimizer uses those gradients to update parameters.

## Centroid

A centroid is the mean position of the data points assigned to a cluster. In K-means, each point is assigned to its nearest centroid, and the centroids are recalculated as the cluster assignments change.

## Cosine similarity

Cosine similarity compares the directions of two nonzero vectors by dividing their dot product by the product of their magnitudes. It is often used to rank embedding vectors by similarity; it is not a probability or a guarantee that two texts mean the same thing.

## Cross-entropy

Cross-entropy measures how different a model's predicted probability distribution is from the target distribution. It penalizes predictions that assign low probability to the correct class. It is commonly used as a classification loss.

## Davies–Bouldin score

The Davies–Bouldin score evaluates how compact and separated clusters are by comparing within-cluster spread with the distance between clusters. Lower scores generally indicate better-separated, more compact clusters.

## Dot product

The dot product multiplies corresponding components of two same-length vectors and adds the results. It produces a scalar and is used in operations such as measuring vector alignment and calculating attention scores.

## Embeddings

An embedding is a learned numerical representation of an item, such as a word or a sentence. A model maps items into vectors so that useful relationships can be compared or processed mathematically.

## Feature standardization

Feature standardization transforms numerical features so that they have a mean of approximately zero and a standard deviation of approximately one. It prevents features with larger numeric ranges from dominating models that use distances or scaled calculations.

## Isolation Forest

An Isolation Forest is an unsupervised anomaly-detection algorithm that isolates observations using many randomly constructed decision trees. Anomalies are usually isolated with fewer splits and receive lower anomaly scores.

## K-means

K-means is a clustering algorithm that divides data into a chosen number, *k*, of groups. It repeatedly assigns each point to the nearest centroid and updates the centroids to reduce the within-cluster squared distances.

## Lexical meaning

Lexical meaning is the meaning associated with a word or phrase in a language. It concerns the words themselves, while interpretation can also depend on context and relationships to other words.

## n_estimators

`n_estimators` is the number of decision trees used in an ensemble model. More trees can improve stability and are less sensitive to individual random partitions, but they also increase training and prediction cost.

## Log loss

Log loss measures how much probability a model assigns to the correct answer, using the negative logarithm of that probability. It strongly penalizes confident predictions that are wrong. For classification, log loss is commonly implemented as cross-entropy.

## Machine learning

Machine learning is a field of computing in which systems learn patterns from data to make predictions or decisions, rather than relying only on rules written for each case.

## Magnitude

A vector's magnitude, also called its norm or length, measures how large it is. For a vector, the Euclidean magnitude is the square root of the sum of its squared components.

## Matrices

A matrix is a rectangular arrangement of numbers in rows and columns. Matrices let neural networks perform many related calculations, such as applying weights to inputs, efficiently.

## Mean squared error

Mean squared error, or MSE, is the average of the squared differences between predicted and target values. It is a common loss for regression and penalizes larger errors more heavily than smaller ones.

## Model

A machine-learning model is a mathematical system that maps inputs to outputs. Training adjusts its parameters using data; after training, the model can make predictions on new inputs.

## Neural network

A neural network is a machine-learning model made of layers of connected computations. It learns patterns by adjusting its parameters during training and uses the learned values to produce outputs.

## Anomaly score

An anomaly score ranks how unusual an observation appears to a model. In an Isolation Forest, lower `decision_function` values are generally more anomalous, while higher values are more normal.

## Binary labels

Binary labels place observations into one of two classes, usually represented as 0 and 1. In anomaly detection, 0 commonly means normal and 1 means anomaly.

## Contamination

Contamination is the fraction of observations that a model expects to be anomalies. In `IsolationForest`, it helps define the anomaly threshold, but it is an assumption unless the true anomaly rate is known.

## Confusion matrix

A confusion matrix counts how predictions compare with actual labels. It reports true negatives, false positives, false negatives, and true positives.

## Ground truth

Ground truth is the known or best-available correct label or value for an observation. It is used to evaluate predictions but is not provided to an unsupervised model during its training.

## Semantic meaning

Semantic meaning is the meaning of words or text as interpreted in context and through their relationships. In semantic search, embeddings provide a learned way to compare this meaning, but the similarity score is only an estimate.

## Normal observation

A normal observation is a data point that follows the pattern learned from the majority of the dataset. It is not necessarily a guaranteed valid case, only a non-anomaly according to the model.

## Outlier

An outlier is an observation with values substantially different from the rest of the dataset. In an Isolation Forest, it is a candidate anomaly identified by its unusually easy isolation.

## Silhouette score

The silhouette score measures how close each point is to its own cluster compared with other clusters. It ranges from -1 to 1; higher scores generally indicate clearer separation between clusters.

## Squared loss

Squared loss is the square of the difference between a prediction and its target. It makes larger errors count more than smaller ones. Mean squared error is the average squared loss across a set of examples.

## Precision

Precision measures the proportion of observations predicted as anomalies that are actually anomalies. Higher precision means fewer false-positive anomaly alerts.

## Recall

Recall measures the proportion of actual anomalies that the model successfully detects. Higher recall means fewer missed anomalies.

## Token

A token is a unit of text processed by a language model. Depending on the tokenizer, it may be a whole word, part of a word, punctuation, or another text unit.

## Tokenization

Tokenization is the process of splitting text into tokens and mapping them to IDs the model can process. The result depends on the tokenizer, so a token is not always a complete word.

## Transformer

A Transformer is a neural-network architecture that uses attention to let tokens exchange information. It processes sequences through attention and other layers, and is widely used in language models and embedding models.

## Unsupervised learning

Unsupervised learning finds patterns in data without training labels. Isolation Forest is unsupervised because it learns from feature values alone and does not require anomaly labels during fitting.

## Vector

A vector is an ordered list of numbers. In machine learning, vectors can represent inputs, model parameters, or embeddings, and their components describe positions in a space with a fixed number of dimensions.

## Weight

A weight is a trainable parameter that controls the influence of a value in a model's calculation. During training, an optimizer updates weights using gradients calculated by backpropagation.
