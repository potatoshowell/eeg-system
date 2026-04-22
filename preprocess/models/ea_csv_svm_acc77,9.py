import numpy as np
from mne.decoding import CSP
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score
from sklearn.model_selection import GridSearchCV

# DANE
X = np.load('../o/euclidean_alignment/X_aligned.npy')
y = np.load('../o/npy/y.npy')
subjects = np.load('../o/npy/subjects.npy')

# PODZIAŁ PO SUBJECTACH
subject_ids = np.arange(1, 110)
np.random.seed(42)
np.random.shuffle(subject_ids)

train_subjects = subject_ids[:87]
val_subjects   = subject_ids[87:98]
test_subjects  = subject_ids[98:]

X_train = X[np.isin(subjects, train_subjects)]
y_train = y[np.isin(subjects, train_subjects)]
X_val   = X[np.isin(subjects, val_subjects)]
y_val   = y[np.isin(subjects, val_subjects)]
X_test  = X[np.isin(subjects, test_subjects)]
y_test  = y[np.isin(subjects, test_subjects)]

# CSP - log=True daje 8 liczb (wariancje) zamiast sygnału czasowego
csp = CSP(n_components=8, reg=None, log=True)
csp.fit(X_train, y_train)

X_tr = csp.transform(X_train)  # (3851, 8)
X_v  = csp.transform(X_val)
X_te = csp.transform(X_test)

print(f'Shape cech: {X_tr.shape}')

# SVM
'''
svm = SVC(kernel='rbf', C=10.0, gamma=0.001)
svm.fit(X_tr, y_train)

print(f'Val:  {accuracy_score(y_val,  svm.predict(X_v)):.4f}')
print(f'Test: {accuracy_score(y_test, svm.predict(X_te)):.4f}') 
#--- Val: 0.6526 Test: 0.7723

'''
param_grid = {
    'C':     [0.1, 1.0, 10.0, 100.0],
    'gamma': ['scale', 'auto', 0.01, 0.001]
}

grid = GridSearchCV(
    SVC(kernel='rbf'),
    param_grid,
    cv=5,
    scoring='accuracy',
    n_jobs=-1,  # wszystkie rdzenie CPU
    verbose=2
)
# Najlepsze parametry: {'C': 10.0, 'gamma': 0.001}

grid.fit(X_tr, y_train)

print(f'Najlepsze parametry: {grid.best_params_}')
print(f'Val:  {accuracy_score(y_val,  grid.predict(X_v)):.4f}') # Val:  0.6437
print(f'Test: {accuracy_score(y_test, grid.predict(X_te)):.4f}') # Test: 0.7790

