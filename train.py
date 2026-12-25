from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier

X, y = load_digits(return_X_y=True)
X = X / 16.0   # pixels 0-16 become 0-1, so they can be used as voltages

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=0, stratify=y)

net = MLPClassifier(hidden_layer_sizes=(16,), max_iter=1500, random_state=0)
net.fit(X_train, y_train)

print("Test accuracy:", net.score(X_test, y_test))
print("Weight shapes:", net.coefs_[0].shape, net.coefs_[1].shape)
