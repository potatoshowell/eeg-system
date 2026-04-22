# oczekiwuje macieży kowariancji / trudne do odpalenia
# from pyriemann.spatialfilters import CSP

from mne.decoding import CSP # działa bezpośrednio na (n_epochs, 64, 641)
import numpy as np


# Wczytaj surowe dane (przed standaryzacją i newaxis!)
X = np.load('../../euclidean_alignment/X_aligned.npy')  # (4748, 64, 641)
y = np.load('../../npy/y.npy')
subjects = np.load('../../npy/subjects.npy')

# Podział po subjectach - identyczny jak poprzednio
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


# log=True - usuwa oś czasu, z czego dostajemy
# jedną liczbę na kanał co podchodzi tylko dla
# ML, nie DL
csp = CSP(n_components=8, reg=None, log=False)
csp.fit(X_train, y_train)

W = csp.filters_[:8]  # (8, 64)
np.save('csp_filters_W.npy', csp.filters_[:8]) # potrzebne do strony

# Zastosuj ręcznie: (n_epochs, 8, 641)
X_train_csp = np.tensordot(W, X_train, axes=[[1], [1]]).transpose(1, 0, 2)
X_val_csp   = np.tensordot(W, X_val,   axes=[[1], [1]]).transpose(1, 0, 2)
X_test_csp  = np.tensordot(W, X_test,  axes=[[1], [1]]).transpose(1, 0, 2)

#print(f'Train CSP: {X_train_csp.shape}') # (3851, 8, 641)

'''np.save('X_train_csp_ea.npy', X_train_csp)
np.save('X_val_csp_ea.npy', X_val_csp)
np.save('X_test_csp_ea.npy', X_test_csp)
np.save('y_train_ea.npy', y_train)
np.save('y_val_ea.npy', y_val)
np.save('y_test_ea.npy', y_test)'''

print('Done')