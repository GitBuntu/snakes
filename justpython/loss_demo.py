import logging

logging.basicConfig(level=logging.INFO)

# Squared error is the loss for one prediction: it measures how far the prediction is from the actual value.
def squared_error(actual, predicted):
    difference = actual - predicted
    result = difference ** 2
    logging.info("Squared error: %f", result)
    return result

# Mean squared error averages the individual losses to score a set of predictions.
def mean_squared_error(actual, predicted):
    if len(actual) != len(predicted):
        raise ValueError("Actual and predicted lists must have the same length.")
    if len(actual) == 0:
        raise ValueError("Actual and predicted lists must not be empty.")
    
    
    squared_errors = [squared_error(a, p) for a, p in zip(actual, predicted)]
    mse = sum(squared_errors) / len(squared_errors)
    logging.info("Mean Squared Error: %f", mse)
    return mse

# Calculate the loss produced by a candidate weight in this simple model.
def loss_at_weight(weight, input_values, actual_values):
    predicted_values = [weight * x for x in input_values]
    return mean_squared_error(actual_values, predicted_values)

# Example usage
if __name__ == "__main__":
    input_values = [1.0, 2.0, 3.0]
    actual_values = [2.0, 4.0, 6.0]

    # Weight controls predictions: this model predicts weight * input.
    weight = 1.0

    # Learning rate controls how much the weight changes in one update.
    learning_rate = 0.1

    # Probe just below and above the current weight to see how the loss changes.
    step_size = 0.1

    for i in range(5):
        loss_lower = loss_at_weight(weight - step_size, input_values, actual_values)
        loss_upper = loss_at_weight(weight + step_size, input_values, actual_values)
        slope = (loss_upper - loss_lower) / (2 * step_size)
        updated_weight = weight - learning_rate * slope
        logging.info("Iteration %d: weight %.4f -> %.4f; slope %.4f", i + 1, weight, updated_weight, slope,)
        weight = updated_weight
        loss_at_weight(weight, input_values, actual_values)