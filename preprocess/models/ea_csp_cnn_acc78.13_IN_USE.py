import numpy as np
import tensorflow as tf


# GPU
gpus = tf.config.list_physical_devices('GPU')
tf.config.set_visible_devices(gpus[0], 'GPU')
tf.config.experimental.set_memory_growth(gpus[0], True)
print("Używam:", gpus[0])


# IMPORT
X_train, y_train = np.load('../o/csp/log_false_csp_ea/X_train_csp_ea.npy'), np.load('../o/csp/log_false_csp_ea/y_train_ea.npy')
X_val, y_val = np.load('../o/csp/log_false_csp_ea/X_val_csp_ea.npy'), np.load('../o/csp/log_false_csp_ea/y_val_ea.npy')
X_test, y_test = np.load('../o/csp/log_false_csp_ea/X_test_csp_ea.npy'), np.load('../o/csp/log_false_csp_ea/y_test_ea.npy')


# STANDARTYZACJA
def standardize(X):
    mean = X.mean(axis=(1, 2), keepdims=True)
    std = X.std(axis=(1, 2), keepdims=True)
    return (X - mean) / std


# DODANIE L. WYMIARÓW (1)
X_train = standardize(X_train)[..., np.newaxis]
X_val   = standardize(X_val)[..., np.newaxis]
X_test  = standardize(X_test)[..., np.newaxis]
print(f'Train: {X_train.shape}')

def data_augmentation(X, y):
    X = tf.cast(X, tf.float32)
    noise = tf.random.normal(shape=tf.shape(X), mean=0.0, stddev=0.01)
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
val_ds = make_dataset(X_val, y_val)
test_ds = make_dataset(X_test, y_test)



# MODEL
input_shape = (8, 641, 1)
inputs = tf.keras.Input(input_shape)


# BLOK 1
x = tf.keras.layers.Conv2D(
    filters=16,
    kernel_size=(1, 8),
    padding='same',
    use_bias=False,
    kernel_initializer='he_normal',
    #kernel_regularizer=tf.keras.regularizers.l2(1e-4) # Ridge
    )(inputs)
x = tf.keras.layers.BatchNormalization()(x)
x = tf.keras.layers.Activation('elu')(x)


# BLOK 2
x = tf.keras.layers.DepthwiseConv2D(
    kernel_size=(8, 1),
    use_bias=False,
    depthwise_regularizer=tf.keras.regularizers.l2(1e-4)
    )(x)
x = tf.keras.layers.BatchNormalization()(x)
x = tf.keras.layers.Activation('elu')(x)
x = tf.keras.layers.AveragePooling2D(pool_size=(1, 4))(x)


# BLOK 3
x = tf.keras.layers.SeparableConv2D(
    filters=16,
    kernel_size=(1, 16),
    padding='same',
    use_bias=False
)(x)
x = tf.keras.layers.BatchNormalization()(x)
x = tf.keras.layers.Activation('elu')(x)
x = tf.keras.layers.AveragePooling2D(pool_size=(1, 4))(x)


# KLASYFIKATOR
x = tf.keras.layers.GlobalAveragePooling2D()(x)  # (None, 16)
x = tf.keras.layers.Dropout(0.6)(x)              # losowo wyłącza 50% neuronów
outputs = tf.keras.layers.Dense(1, activation='sigmoid')(x)  # 0=lewa, 1=prawa
model = tf.keras.Model(inputs, outputs)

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

model.evaluate(test_ds) # loss: 0.4975 - accuracy: 0.7813


#model.save('eegnet_ea_csp.keras')
#print('Model zapisany!')