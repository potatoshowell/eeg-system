import numpy as np
import tensorflow as tf

# Użycie GPU?
gpus = tf.config.list_physical_devices('GPU')
tf.config.set_visible_devices(gpus[0], 'GPU')
tf.config.experimental.set_memory_growth(gpus[0], True)
print("Używam:", gpus[0])


X = np.load('../o/npy/X.npy')
y = np.load('../o/npy/y.npy')
subjects = np.load('../o/npy/subjects.npy')

# Podział po subjectach, żebyś uniknąć zależności od nich
subject_ids = np.arange(1, 110)
np.random.seed(42)
np.random.shuffle(subject_ids)

train_subjects = subject_ids[:87]
val_subjects   = subject_ids[87:98]
test_subjects  = subject_ids[98:]

# Maskowanie
X_train = X[np.isin(subjects, train_subjects)]
y_train = y[np.isin(subjects, train_subjects)]

X_val   = X[np.isin(subjects, val_subjects)]
y_val   = y[np.isin(subjects, val_subjects)]

X_test  = X[np.isin(subjects, test_subjects)]
y_test  = y[np.isin(subjects, test_subjects)]

# Standaryzacja osobno dla każdego zbioru
def standardize(X):
    mean = X.mean(axis=(1, 2), keepdims=True)
    std = X.std(axis=(1, 2), keepdims=True)
    return (X - mean) / std

# Standartyzacja oraz dodanie liczby kanałów
X_train = standardize(X_train)[..., np.newaxis]
X_val   = standardize(X_val)[..., np.newaxis]
X_test  = standardize(X_test)[..., np.newaxis]

#print(f'Train: {X_train.shape}') (3851, 64, 641, 1)
#print(f'Val:   {X_val.shape}') (449, 64, 641, 1)
#print(f'Test:  {X_test.shape}') (448, 64, 641, 1)
def data_augmentation(X, y):
    X = tf.cast(X, tf.float32)
    noise = tf.random.normal(shape=tf.shape(X), mean=0.0, stddev=0.05)
    return X + noise, y

def make_dataset(X, y, shuffle=False, augment=False, batch_size=32):
    ds = tf.data.Dataset.from_tensor_slices((X, y))
    if shuffle:
        ds = ds.shuffle(buffer_size=len(X), seed=42)
    if augment:
        ds = ds.map(data_augmentation, num_parallel_calls=tf.data.AUTOTUNE)
    ds = ds.batch(batch_size).prefetch(tf.data.AUTOTUNE)
    return ds

train_ds = make_dataset(X_train, y_train, shuffle=True, augment=True)
val_ds   = make_dataset(X_val,   y_val)
test_ds  = make_dataset(X_test,  y_test)



# Model
input_shape = (64, 641, 1)

inputs = tf.keras.Input(shape=input_shape)


# Blok 1 - konwolucja czasowa
# Filtr (1, 64) - przesuwa się wzdłuż czasu, widzi jedną elektrodę naraz
# 16 filtrów - sieć nauczy się 16 różnych wzorców czasowych
x = tf.keras.layers.Conv2D(
    filters=16,
    kernel_size=(1, 64),
    padding='same',
    use_bias=False,
    kernel_initializer='he_normal',
    #kernel_regularizer=tf.keras.regularizers.l2(1e-4) # Ridge
    )(inputs)
x = tf.keras.layers.BatchNormalization()(x)
x = tf.keras.layers.Activation('elu')(x)
#print(x.shape)     # (None, 64, 641, 16)  - batch size jeście nie znany


# Blok 2 - konwolucja przestrzenna
# Filtr (64, 1) - patrzy na wszystkie elektrody naraz
# use_bias=False bo zaraz BatchNorm
# filtry zostają te same
x = tf.keras.layers.DepthwiseConv2D(
    kernel_size=(64, 1),
    use_bias=False,
    depthwise_regularizer=tf.keras.regularizers.l2(1e-4)
    )(x)
x = tf.keras.layers.BatchNormalization()(x)
x = tf.keras.layers.Activation('elu')(x)
x = tf.keras.layers.AveragePooling2D(pool_size=(1, 4))(x) # 641 / 4 → 160
#print(x.shape)      # (None, 1, 160, 16)


# Blok 3 - separable conv (łączy wzorce przestrzenno-czasowe)
x = tf.keras.layers.SeparableConv2D(
    filters=16,
    kernel_size=(1, 16),
    padding='same',
    use_bias=False
)(x)
x = tf.keras.layers.BatchNormalization()(x)
x = tf.keras.layers.Activation('elu')(x)
x = tf.keras.layers.AveragePooling2D(pool_size=(1, 4))(x)


# Blok 4 - klasyfikator
    # Flatten od światu cnn
x = tf.keras.layers.GlobalAveragePooling2D()(x)  # (None, 16)
x = tf.keras.layers.Dropout(0.6)(x)              # losowo wyłącza 50% neuronów
outputs = tf.keras.layers.Dense(1, activation='sigmoid')(x)  # 0=lewa, 1=prawa
model = tf.keras.Model(inputs, outputs)
#model.summary()

model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=2e-4),
    loss='binary_crossentropy',
    metrics=['accuracy']
)

history = (model.fit(
    train_ds,
    validation_data=val_ds,
    epochs=50,
    callbacks=[
        tf.keras.callbacks.EarlyStopping(
            patience=10,
            restore_best_weights=True
        )
    ]
))


model.evaluate(test_ds)
# accuracy: 0.6253 - loss: 0.6246
# accuracy: 0.6316 - loss: 0.6160 -