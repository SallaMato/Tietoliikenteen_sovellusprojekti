#####################################################################
#
# Random forest code explained and teached with
# accelometer data
#
# Key issues to understand
# 1. Bootstrap sampling = Training data for each tree is different
# 2. Only subset of features are used when training a tree. Features with
#    accelometer data are X,Y,Z values
# 3. 1 and 2 together makes trees to look the problem from different perspective
# 4. Gini impurity is used to search for optimal threshold for a feature
# 5. Leaf (lehti)= end of tree branch and always has a prediction value
# 6. Node (solmu) = divides tree to left and righ branch with certain
#    feature and learned threshold
####################################################################

import numpy as np
import matplotlib.pyplot as plt
from collections import Counter
from numpy import genfromtxt

# Plotting enabled/disabled
plot: bool = False

# =======================================
# 1. Gini impurity
# =======================================
def gini_impurity(y):
    counts = Counter(y)       # how many times labels 0,1,2,3,4,5 occur
    total = len(y)
                              # count / total is for examle 100/600
                              # if all the labels are the same, gini = 0
                              # if all the labels are equaly likely
                              # gini = (C-1)/C, where C = number of labels
                              # gini approaches 1, whem labels>>1


    return 1 - sum((count / total) ** 2 for count in counts.values())


# =======================================
# 2. Let's find best split for a one feature
# =======================================
def find_best_split(X_column, y):

    # Sort according to values (makes it easier to find split position)
    sorted_idx = X_column.argsort()
    X_sorted = X_column[sorted_idx]
    y_sorted = y[sorted_idx]

    best_gain = 0
    best_threshold = None

    parent_gini = gini_impurity(y)

    for i in range(1, len(y)):
        if X_sorted[i] == X_sorted[i - 1]:  # looking for position where
            continue                        # consecutive values are not
                                            # the same

        threshold = (X_sorted[i] + X_sorted[i - 1]) / 2

        left_y = y_sorted[:i]
        right_y = y_sorted[i:]

        g_left = gini_impurity(left_y)
        g_right = gini_impurity(right_y)

        n = len(y)
        # weighted gini calculated at child nodes
        gain = parent_gini - (len(left_y)/n)*g_left - (len(right_y)/n)*g_right

        if gain > best_gain:
            best_gain = gain
            best_threshold = threshold

    return best_threshold, best_gain


# =======================================
# 3. Decision Tree Node
# =======================================
class TreeNode:
    def __init__(self, feature=None, threshold=None, left=None, right=None, prediction=None):
        self.feature = feature        # features in our example are (X,Y,Z)
        self.threshold = threshold    # splitting threshold
        self.left = left
        self.right = right
        self.prediction = prediction  # Will have value only if leaf node


# =======================================
# 4. Decision Tree
# =======================================
class DecisionTree:
    def __init__(self, max_depth=3, feature_subsample=2):
        self.max_depth = max_depth
        self.feature_subsample = feature_subsample  # using only 2 features
        self.root = None                            # othervice trees are
                                                    # too similar

    def fit(self, X, y, depth=0):
        if depth >= self.max_depth or len(set(y)) == 1:   # max depth or all
                                                          # values have same
                                                          # label
            prediction = Counter(y).most_common(1)[0][0]  # calculates the most
            return TreeNode(prediction=prediction)        # common label

        n_features = X.shape[1]         # X,Y,Z data case n_features = 3
                                        # as our data X.shape = 600,3

        # Random feature selected from 2 feature set
        feature_indices = np.random.choice(n_features, self.feature_subsample, replace=False)

        best_feature = None
        best_threshold = None
        best_gain = 0

        # Find best split from selected features
        for f in feature_indices:
            threshold, gain = find_best_split(X[:, f], y)
            if gain > best_gain:
                best_gain = gain
                best_feature = f
                best_threshold = threshold

        # if there is no gain → make a leaf
        if best_gain == 0 or best_threshold is None:
            prediction = Counter(y).most_common(1)[0][0]
            return TreeNode(prediction=prediction)

        # split based on searhed best feature and threshold
        left_idx = X[:, best_feature] < best_threshold
        right_idx = ~left_idx
        # fit function is called recursively until we end up to leaf

        left_child = self.fit(X[left_idx], y[left_idx], depth+1)
        right_child = self.fit(X[right_idx], y[right_idx], depth+1)

        node = TreeNode(
            feature=best_feature,
            threshold=best_threshold,
            left=left_child,
            right=right_child
        )

        if depth == 0:
            self.root = node

        return node

    def predict_one(self, x):
        node = self.root
        while node.prediction is None:
            if x[node.feature] < node.threshold:
                node = node.left
            else:
                node = node.right
        return node.prediction

    def predict(self, X):
        return np.array([self.predict_one(x) for x in X])


    def print_tree(self, node=None, depth=0):
        if node is None:
            node = self.root

        indent = "  " * depth
        if node.prediction is not None:
            print(f"{indent}Leaf: predict={node.prediction} if branc {node}")


        else:
            print(f"{indent}Node: feature={node.feature}, threshold={node.threshold:.3f} else branch {node}")


            self.print_tree(node.left, depth + 1)
            self.print_tree(node.right, depth + 1)
        

# =======================================
# 5. Random Forest
# =======================================
class RandomForest:
    def __init__(self, n_estimators=10, max_depth=3, feature_subsample=2):
        self.n_estimators = n_estimators
        self.trees = []
        self.max_depth = max_depth
        self.feature_subsample = feature_subsample

    def fit(self, X, y):
        n = len(y)
        for _ in range(self.n_estimators):

            idx = np.random.choice(n, n, replace=True)
            X_sample = X[idx]
            y_sample = y[idx]

            tree = DecisionTree(
                max_depth=self.max_depth,
                feature_subsample=self.feature_subsample
            )
            tree.fit(X_sample, y_sample)
            self.trees.append(tree)

    def predict(self, X):
        tree_preds = np.array([tree.predict(X) for tree in self.trees])
        # Äänestys
        preds = []
        for col in tree_preds.T:
            preds.append(Counter(col).most_common(1)[0][0])
        return np.array(preds)


# =======================================
# 6. LET'S GENERATE ACCELOMETER DATA
# =======================================
np.random.seed(0)
# There are 6 classes:
# X direction down => X = 1800, label = 0
# X direction up      => X = 1200, label = 1
# Y direction down => Y = 1800, label = 2
# Y direction up      => Y = 1200, label = 3
# Z direction down => Z = 1800, label = 4
# Z direction up      => Z = 1200, label = 5

# Read x down data and add direction label 0 into each row of the dataset
x_down_data = genfromtxt('data/0/data_0_S16000_1796115876.csv', delimiter=',')
new_col = np.full((16000, 1), 0)
x_down_data = np.hstack((x_down_data, new_col))

# Read x up data and add direction label 1 into each row of the dataset
x_up_data = genfromtxt('data/1/data_1_S16000_1796115931.csv', delimiter=',')
new_col = np.full((16000, 1), 1)
x_up_data = np.hstack((x_up_data, new_col))

# Read y down data and add direction label 2 into each row of the dataset
y_down_data = genfromtxt('data/2/data_2_S16000_1796116007.csv', delimiter=',')
new_col = np.full((16000, 1), 2)
y_down_data = np.hstack((y_down_data, new_col))

# Read y up data and add direction label 3 into each row of the dataset
y_up_data = genfromtxt('data/3/data_3_S16000_1796116049.csv', delimiter=',')
new_col = np.full((16000, 1), 3)
y_up_data = np.hstack((y_up_data, new_col))

# Read z down data and add direction label 4 into each row of the dataset
z_down_data = genfromtxt('data/4/data_4_S16000_1796116129.csv', delimiter=',')
new_col = np.full((16000, 1), 4)
z_down_data = np.hstack((z_down_data, new_col))

# Read z down data and add direction label 5 into each row of the dataset
z_up_data = genfromtxt('data/5/data_5_S16000_1796116164.csv', delimiter=',')
new_col = np.full((16000, 1), 5)
z_up_data = np.hstack((z_up_data, new_col))

# Combine into a single dataset
dataset = np.vstack([
    x_down_data,
    x_up_data,
    y_down_data,
    y_up_data,
    z_down_data,
    z_up_data
])

# Shuffle to make it more random and avoid any bias
np.random.shuffle(dataset)

y_data = dataset[:,3]
X_data = dataset[:,0:3]

N = dataset.shape[0]

# Train/test
idx = int(0.7 * N)
# idx = int(0.01 * N)
X_train, X_test = X_data[:idx], X_data[idx:]
y_train, y_test = y_data[:idx], y_data[idx:]


# =======================================
# 7. OPETETAAN OMA RANDOM FOREST
# =======================================
forest = RandomForest(n_estimators=10, max_depth=4, feature_subsample=2)
forest.fit(X_train, y_train)

print("Random Forest teached!\n")


# =======================================
# 8. INFERENCE = PREDICTING WITH THE MODEL
# =======================================
# Correct predictions (labels) should be: 1 (X_UP), 2 (Y_DOWN), 5 (Z_UP)
new_samples = np.array([[1300, 1650, 1550], [1600, 1990, 1590], [1543, 1600, 1299]])

pred = forest.predict(new_samples)

print("Predictions:\n")
for i, p in enumerate(pred):
    print(f"  Measurement {i+1}: label {p}")

if plot:
    fig = plt.figure()
    ax = fig.add_subplot(111, projection='3d')

    ax.scatter(dataset[:,0], dataset[:,1], dataset[:,2],color='red')

    # Akselien nimet
    ax.set_xlabel('X-akseli')
    ax.set_ylabel('Y-akseli')
    ax.set_zlabel('Z-akseli')

    plt.show()

for tree in forest.trees:
    tree.print_tree()

def assign_indices(node, node_to_index, ordered_nodes):
    if node is None:
        return

    if node in node_to_index:
        return

    node_to_index[node] = len(ordered_nodes)
    ordered_nodes.append(node)

    assign_indices(node.left, node_to_index, ordered_nodes)
    assign_indices(node.right, node_to_index, ordered_nodes)

def get_node_c_strings(tree):
    node_to_index = {}
    ordered_nodes = []   
    assign_indices(tree.root, node_to_index, ordered_nodes)
    
    nodes = []
    for node in ordered_nodes:
        if node.prediction is not None:
            nodes.append(f"   {{-1, -1, -1, -1, {int(node.prediction)}}},\n")

        else:
            left_index = node_to_index[node.left]
            right_index = node_to_index[node.right]
            nodes.append(f"   {{{int(node.threshold)}, {node.feature}, {left_index}, {right_index}, -1}},\n")

    return nodes

def forest_to_c_string(forest, max_nodes_per_tree):
    content = f"""
#include <stdint.h>

#define FEATURE_X (0)
#define FEATURE_Y (1)
#define FEATURE_Z (2)
    
typedef struct TreeNode
{{
  int16_t threshold;  // Splitting threshold
  int8_t feature;     // Features (X, Y, Z)
  int8_t left_index;  // Index to the left node  (< threshold)
  int8_t right_index; // Index to the right node (>= threshold)
  int8_t prediction;  // Prediction (if this is a leaf node, otherwise -1)
}};\n
"""

    content += f"""
struct TreeNode forest[{len(forest.trees)}][{max_nodes_per_tree}] =
{{\n"""

    for tree in forest.trees:    
        tree_node_c_strings = get_node_c_strings(tree)
        content += " {\n"

        for node in tree_node_c_strings:
            content += node

        content += " },\n"
    content += "};"
    return content


filename = f"forest.h"
content = forest_to_c_string(forest, 20)

if content:
    with open(filename, "w", encoding="utf-8") as tiedosto:
        tiedosto.write(content)
