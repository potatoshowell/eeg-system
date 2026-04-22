import numpy as np
import onnxruntime as ort
import os
import tempfile
import mne
mne.set_log_level('WARNING')

MODEL_PATH = os.path.join(os.path.dirname(__file__), '..', 'ml', 'eegnet_ea_csp.onnx')
CSP_PATH   = os.path.join(os.path.dirname(__file__), '..', 'ml', 'csp_filters_W.npy')

_session = None
_W = None


def _get_session():
    global _session
    if _session is None:
        _session = ort.InferenceSession(MODEL_PATH)
    return _session


def _get_csp():
    global _W
    if _W is None:
        _W = np.load(CSP_PATH)  # (8, 64)
    return _W


def euclidean_alignment(X: np.ndarray) -> np.ndarray:
    """X: (n_epochs, 64, 641)"""
    covs = np.array([ep @ ep.T / ep.shape[1] for ep in X])
    R = covs.mean(axis=0)
    eigvals, eigvecs = np.linalg.eigh(R)
    eigvals = np.maximum(eigvals, 1e-10)
    R_inv_sqrt = eigvecs @ np.diag(eigvals ** -0.5) @ eigvecs.T
    return np.array([R_inv_sqrt @ ep for ep in X])


def apply_csp(X: np.ndarray) -> np.ndarray:
    """X: (n_epochs, 64, 641) → (n_epochs, 8, 641)"""
    W = _get_csp()
    return np.tensordot(W, X, axes=[[1], [1]]).transpose(1, 0, 2)


def standardize(X: np.ndarray) -> np.ndarray:
    mean = X.mean(axis=(1, 2), keepdims=True)
    std  = X.std(axis=(1, 2), keepdims=True)
    std  = np.where(std < 1e-8, 1e-8, std)
    return (X - mean) / std


def predict_from_edf(edf_bytes: bytes) -> dict:
    """
    Przyjmuje surowe bajty pliku .edf,
    robi pełny preprocessing i zwraca wyniki klasyfikacji dla każdej epoki.
    """
    # Zapisz tymczasowo na dysk (MNE wymaga pliku)
    with tempfile.NamedTemporaryFile(suffix='.edf', delete=False) as f:
        f.write(edf_bytes)
        tmp_path = f.name

    try:
        raw = mne.io.read_raw_edf(tmp_path, preload=True, verbose=False)
        raw.filter(8.0, 30.0, verbose=False)

        events, event_id = mne.events_from_annotations(raw, verbose=False)

        # Filtruj tylko T1 i T2
        valid = {k: v for k, v in event_id.items() if k in ('T1', 'T2')}
        if not valid:
            return {
                "error": "Brak adnotacji T1/T2 w pliku — upewnij się że to run z zadaniem (R03, R04, R07, R08, R11, R12)",
                "epochs": [],
                "summary": {}
            }

        epochs = mne.Epochs(
            raw, events, event_id=valid,
            tmin=0.0, tmax=4.0,
            baseline=None, preload=True, verbose=False
        )

        X = epochs.get_data()       # (n, 64, 641)
        y = epochs.events[:, 2]     # etykiety z pliku

        # Mapowanie event_id → nazwa
        id_to_name = {v: k for k, v in event_id.items()}

        if X.shape[2] != 641:
            # Przytnij lub odrzuć
            if X.shape[2] > 641:
                X = X[:, :, :641]
            else:
                return {"error": f"Za krótkie epoki: {X.shape[2]} próbek (oczekiwano 641)", "epochs": [], "summary": {}}

        # Upewnij się że mamy 64 kanały
        if X.shape[1] != 64:
            return {"error": f"Oczekiwano 64 kanałów, plik ma {X.shape[1]}", "epochs": [], "summary": {}}

        # Pipeline
        X_ea  = euclidean_alignment(X)
        X_csp = apply_csp(X_ea)
        X_std = standardize(X_csp)
        X_in  = X_std[..., np.newaxis].astype(np.float32)  # (n, 8, 641, 1)

        session = _get_session()
        input_name = session.get_inputs()[0].name
        scores = session.run(None, {input_name: X_in})[0].flatten()  # (n,)

        results = []
        for i, (score, label_id) in enumerate(zip(scores, y)):
            prob = float(score)
            predicted = "Right" if prob >= 0.5 else "Left"
            confidence = prob if prob >= 0.5 else 1.0 - prob
            true_label = "Left" if id_to_name.get(label_id, '') == 'T1' else "Right"

            results.append({
                "epoch": i + 1,
                "predicted": predicted,
                "true_label": true_label,
                "confidence": round(confidence, 4),
                "raw_score": round(prob, 4),
                "correct": predicted == true_label,
            })

        # Podsumowanie
        n = len(results)
        correct = sum(r["correct"] for r in results)
        left_count  = sum(1 for r in results if r["predicted"] == "Left")
        right_count = sum(1 for r in results if r["predicted"] == "Right")

        summary = {
            "total_epochs": n,
            "correct": correct,
            "accuracy": round(correct / n, 4) if n else 0,
            "left_predicted": left_count,
            "right_predicted": right_count,
        }

        return {"epochs": results, "summary": summary, "error": None}

    finally:
        os.unlink(tmp_path)
