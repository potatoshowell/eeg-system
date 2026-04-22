import mne
from mne import events_from_annotations, Epochs
import os
import numpy as np

all_subjects = []
all_epochs = []
all_labels = []

dataset_path = r'/files'

for subject_id in range(1, 110): # S001 do S109
    subject = f'S{subject_id:03d}' # f'S{1:03d}' → 'S001'

    for run in [4, 8, 12]:
        file_path = os.path.join(dataset_path, subject, f'{subject}R{run:02d}.edf')

        if not os.path.exists(file_path):
            continue

        try:
            raw = mne.io.read_raw_edf(file_path, preload=True, verbose=True)
            raw.filter(8.0, 30.0, verbose=True)

            events, event_id = events_from_annotations(raw, verbose=True)

            epochs = Epochs(raw, events, event_id={'T1':2, 'T2':3},
                            tmin=0.0, tmax=4.0, baseline=None,
                            preload=True, verbose=True)

            data = epochs.get_data()    # (n, 64, 641)
            labels = epochs.events[:, 2] # [2, 3, 2, 3, ...]

            if data.shape[2] != 641:
                print(f'Pomijam {subject} R{run:02d} - zła długość: {data.shape[2]}')
                continue

            all_epochs.append(data)
            all_labels.append(labels)
            all_subjects.append(np.full(len(data), subject_id))

        except Exception as e:
            print(f'Problem z {subject} R{run:02d}: {e}')

X = np.concatenate(all_epochs, axis=0)
y = np.concatenate(all_labels, axis=0)
subjects = np.concatenate(all_subjects, axis=0)

# Zamiana etykiet 2/3 na 0/1
y = y - 2  # T1=2 → 0 (lewa), T2=3 → 1 (prawa)

print(f'X shape: {X.shape}') # (4748, 64, 641)
print(f'y shape: {y.shape}') # (4748,)
print(f'Etykiety shape: {np.unique(y, return_counts=True)}') # ile występuje każda próbka
# Etykiety shape: (array([0, 1]), array([2396, 2352], dtype=int64))

np.save('X.npy', X)
np.save('y.npy', y)
np.save('subjects.npy', subjects)

print('Done')