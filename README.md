# EEG Motor Imagery System

Projekt na zaliczenie przedmiotu - aplikacja webowa do analizy sygnałów EEG z klasyfikacją wyobraźni ruchu rąk przy użyciu sieci neuronowej.

Aplikacja webowa do analizy sygnałów EEG z klasyfikacją wyobraźni ruchu rąk przy użyciu sieci neuronowej. Po wgraniu pliku .edf z nagraniem EEG, sygnał jest przetwarzany i klasyfikowany - model określa czy badany wyobrażał sobie ruch lewej czy prawej ręki. Model osiąga dokładność 78% na zbiorze testowym (109 osób, dataset PhysioNet).

## Jak uruchomić

Wymagany jest Docker Desktop. Po sklonowaniu repozytorium i wejściu do folderu projektu należy wykonać:

    docker-compose up --build

Po uruchomieniu dostępne są:

- http://localhost:5173 - aplikacja
- http://localhost:8000/docs - dokumentacja API
- http://localhost:3000 - Grafana, monitoring (admin/admin)
- http://localhost:9090 - Prometheus, metryki

## Co robi aplikacja

Po założeniu konta i zalogowaniu możliwe jest wgrywanie plików .edf z danymi EEG. Aplikacja automatycznie filtruje sygnał (8-30 Hz), wyrównuje dane metodą Euclidean Alignment, nakłada filtry CSP i klasyfikuje każdą epokę modelem CNN. Wyniki prezentowane są w tabeli - dla każdej epoki widoczna jest przewidziana klasa, pewność klasyfikacji oraz informacja czy model popełnił błąd

Historia badań jest zapisywana w bazie, można filtrować po dacie i typie, eksportować do CSV lub JSON.

## Model

Sieć CNN trenowana na publicznie dostępnym datasecie PhysioNet EEG Motor Movement/Imagery (109 osób, 64 kanały EEG, częstotliwość próbkowania 160 Hz).

Pipeline:
1. Filtrowanie pasmowe 8-30 Hz (pasma mu i beta, aktywne podczas wyobraźni ruchu)
2. Euclidean Alignment - wyrównanie danych między osobami
3. CSP (Common Spatial Patterns) - redukcja do 8 komponentów przestrzennych
4. Standaryzacja
5. Klasyfikacja siecią CNN

Model zapisany w formacie ONNX, inferecja przez onnxruntime bezpośrednio w backendzie.

## Stack

Backend: Python 3.10, FastAPI, SQLAlchemy, PostgreSQL

Frontend: React 18, Vite, Tailwind CSS

Infrastruktura: Docker, docker-compose, Prometheus, Grafana

Testy: pytest, 12 testów, wszystkie przechodzą

## Testy

    docker exec eeg_backend pytest tests/ -v

## Struktura

    eeg-system/
    +-- backend/
    |   |-- app/
    |   |   |-- models/       modele bazy danych
    |   |   |-- routers/      endpointy API
    |   |   |-- predictor.py  pipeline przetwarzania i inferecja ONNX
    |   |   |-- main.py       FastAPI
    |   |-- ml/               model .onnx i filtry CSP (nie w repo)
    |   |-- tests/
    +-- frontend/
    |   |-- src/
    |       |-- pages/        strony aplikacji
    |       |-- components/   komponenty UI
    |       |-- services/     komunikacja z API
    +-- monitoring/
    |   |-- prometheus.yml
    |   |-- grafana-dashboard.json
    +-- docker-compose.yml

## Dataset i cytowanie

Model wytrenowany na:

Schalk G., McFarland D.J., Hinterberger T., Birbaumer N., Wolpaw J.R.
BCI2000: A General-Purpose Brain-Computer Interface (BCI) System.
IEEE Transactions on Biomedical Engineering 51(6):1034-1043, 2004.

Goldberger A., et al. PhysioBank, PhysioToolkit, and PhysioNet.
Circulation 101(23), 2000. https://doi.org/10.13026/C28G6P

Dataset dostępny na https://physionet.org/content/eegmmidb/1.0.0/
Licencja: Open Data Commons Attribution License v1.0 https://physionet.org/content/eegmmidb/view-license/1.0.0/

## Preprocessing i trening modelu

Folder `preprocess/` zawiera cały pipeline przygotowania danych i treningu:

    preprocess/
    |-- 1_numpy/
    |   |-- from_eeg_to_np.py       wczytanie plików .edf, filtrowanie, ekstrakcja epok
    |-- 2_euclidean_alignment/
    |   |-- npy_to_ea.py             wyrównanie danych między osobami (EA)
    |-- 3_csp/
    |   |-- np_to_csp_ea.py          filtrowanie przestrzenne CSP
    |   |-- csp_filters_W.npy        zapisane filtry CSP (potrzebne do inferecji)
    |-- models/
        |-- ea_csp_cnn_acc78.13/     skrypt treningu finalnego modelu
        |-- model_to_onnx.py         konwersja Keras → ONNX
        |-- eegnet_ea_csp.onnx       model gotowy do użycia

Pliki z danymi (.npy powyżej kilku MB, .keras) nie są w repozytorium ze względu na rozmiar.
Surowe dane EEG dostępne na https://physionet.org/content/eegmmidb/1.0.0/
