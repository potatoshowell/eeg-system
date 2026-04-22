import tf2onnx
import tensorflow as tf
import numpy as np
import onnx

model = tf.keras.models.load_model('eegnet_ea_csp.keras')

# Eksport do .onnx
input_ = [tf.TensorSpec(shape=(None, 8, 641, 1), dtype=tf.float32, name='input')]

model_, _ = tf2onnx.convert.from_keras(
    model,
    input_signature=input_,
    opset=17,
    output_path='eegnet_ea_csp.onnx'
)

print('Gotowe')

# SPRAWDZENIE

model = onnx.load("eegnet_ea_csp.onnx")
onnx.checker.check_model(model)
print("ONNX OK")