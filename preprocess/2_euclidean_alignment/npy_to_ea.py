import numpy as np

X = np.load('/preprocess/o/npy/X.npy')
y = np.load('/preprocess/o/npy/y.npy')
subjects = np.load('/preprocess/o/npy/subjects.npy')


def euclidean_alignment(X_subject):
    """
    X_subject: (n_epochs, 64, 641)
    Wyrównuje dane jednego subjecta względem jego własnej średniej macierzy kowariancji
    """
    # Oblicz macierz kowariancji dla każdej epoki
    # (n_epochs, 64, 64)
    covs = np.array([ep @ ep.T / ep.shape[1] for ep in X_subject])

    # Średnia macierz kowariancji dla tego subjecta
    R = covs.mean(axis=0)  # (64, 64)

    # R^(-1/2) - pierwiastek z odwrotności macierzy
    eigvals, eigvecs = np.linalg.eigh(R)
    R_inv_sqrt = eigvecs @ np.diag(eigvals ** -0.5) @ eigvecs.T

    # Zastosuj wyrównanie do każdej epoki
    X_aligned = np.array([R_inv_sqrt @ ep for ep in X_subject])

    return X_aligned


# Zastosuj EA osobno dla każdego subjecta
X_aligned = np.zeros_like(X)
for sid in np.unique(subjects):
    mask = subjects == sid
    X_aligned[mask] = euclidean_alignment(X[mask])

print(f'X_aligned shape: {X_aligned.shape}')  # (4748, 64, 641)

np.save('X_aligned.npy', X_aligned)
print('Done')