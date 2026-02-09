import os
import json
import numpy as np
import matplotlib.pyplot as plt
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.optimizers import Adam
from zipfile import ZipFile
import splitfolders
import cv2

# =========================
# CONFIGURATION (LOCAL SETUP)
# =========================
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
ZIP_PATH = os.path.join(ROOT_DIR, "C:\\Users\\Prajwal S\\OneDrive\\Desktop\\plantmain\\newplantvillage (1).zip")
EXTRACT_DIR = os.path.join(ROOT_DIR, "newplantvillage")
SPLIT_DIR = os.path.join(ROOT_DIR, "output")
TEST_DIR = os.path.join(ROOT_DIR, "test_imgs")

MODEL_BEST_PATH = os.path.join(ROOT_DIR, "abc.h5")
MODEL_FINAL_PATH = os.path.join(ROOT_DIR, "model.h5")

IMG_SIZE = (200, 200)
BATCH_SIZE = 128
EPOCHS = 12
LEARNING_RATE = 0.0005

print("\n================= PLANT DISEASE TRAINING PIPELINE =================")

# =========================
# STEP 1 — UNZIP DATASET
# =========================
print("\n[STEP 1] Checking dataset zip...")

if not os.path.exists(ZIP_PATH):
    raise FileNotFoundError(f"Dataset zip not found at: {ZIP_PATH}")

if not os.path.exists(EXTRACT_DIR):
    print("➡ Unzipping dataset...")
    with ZipFile(ZIP_PATH, 'r') as zipObj:
        zipObj.extractall(ROOT_DIR)
    print("✅ Dataset unzipped successfully.")
else:
    print("✅ Dataset already extracted.")

# =========================
# STEP 2 — GET CLASS NAMES
# =========================
print("\n[STEP 2] Reading class folders...")

classes_train = sorted([
    x for x in os.listdir(EXTRACT_DIR)
    if os.path.isdir(os.path.join(EXTRACT_DIR, x))
])

print(f"✅ Total Classes Found: {len(classes_train)}")
print(classes_train)

# =========================
# STEP 3 — TRAIN/VAL SPLIT
# =========================
print("\n[STEP 3] Preparing train/validation split...")

if not os.path.exists(SPLIT_DIR):
    print("➡ Splitting dataset (80% train / 20% val)...")
    splitfolders.ratio(EXTRACT_DIR, output=SPLIT_DIR, seed=1337, ratio=(.8, .2))
    print("✅ Dataset split completed.")
else:
    print("✅ Split already exists.")

# =========================
# STEP 4 — DATA GENERATORS
# =========================
print("\n[STEP 4] Creating data generators...")

train_datagen = ImageDataGenerator(rescale=1/255)
val_datagen = ImageDataGenerator(rescale=1/255)

train_generator = train_datagen.flow_from_directory(
    os.path.join(SPLIT_DIR, "train"),
    target_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    classes=classes_train,
    class_mode='categorical'
)

val_generator = val_datagen.flow_from_directory(
    os.path.join(SPLIT_DIR, "val"),
    target_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    classes=classes_train,
    class_mode='categorical'
)

print("✅ Data generators ready.")

# =========================
# STEP 5 — MODEL DEFINITION
# =========================
print("\n[STEP 5] Building CNN model...")

model = tf.keras.models.Sequential([
    tf.keras.layers.Conv2D(16, (3, 3), activation='relu', input_shape=(200, 200, 3)),
    tf.keras.layers.BatchNormalization(),
    tf.keras.layers.MaxPooling2D(2, 2),

    tf.keras.layers.Conv2D(32, (3, 3), activation='relu'),
    tf.keras.layers.BatchNormalization(),
    tf.keras.layers.MaxPooling2D(2, 2),

    tf.keras.layers.Conv2D(64, (3, 3), activation='relu'),
    tf.keras.layers.BatchNormalization(),
    tf.keras.layers.MaxPooling2D(2, 2),

    tf.keras.layers.Conv2D(64, (3, 3), activation='relu'),
    tf.keras.layers.BatchNormalization(),
    tf.keras.layers.MaxPooling2D(2, 2),

    tf.keras.layers.Conv2D(64, (3, 3), activation='relu'),
    tf.keras.layers.BatchNormalization(),
    tf.keras.layers.MaxPooling2D(2, 2),

    tf.keras.layers.Flatten(),
    tf.keras.layers.Dense(128, activation='relu'),
    tf.keras.layers.Dense(34, activation='softmax')
])

model.summary()
print("✅ Model built successfully.")

# =========================
# STEP 6 — COMPILE MODEL
# =========================
print("\n[STEP 6] Compiling model...")

model.compile(
    loss='categorical_crossentropy',
    optimizer=Adam(learning_rate=LEARNING_RATE),
    metrics=['accuracy']
)

print("✅ Model compiled.")

# =========================
# STEP 7 — TRAINING
# =========================
print("\n[STEP 7] Starting training...")

steps_per_epoch = train_generator.n // train_generator.batch_size
validation_steps = val_generator.n // val_generator.batch_size

checkpoint = keras.callbacks.ModelCheckpoint(
    MODEL_BEST_PATH,
    monitor='val_loss',
    verbose=1,
    save_best_only=True,
    save_weights_only=False,
    mode='auto'
)

history = model.fit(
    x=train_generator,
    steps_per_epoch=steps_per_epoch,
    epochs=EPOCHS,
    validation_data=val_generator,
    validation_steps=validation_steps,
    callbacks=[checkpoint]
)

print("✅ Training completed successfully.")

# =========================
# STEP 8 — SAVE FINAL MODEL
# =========================
print("\n[STEP 8] Saving final model...")
keras.models.save_model(model, MODEL_FINAL_PATH)
print(f"✅ Final model saved at: {MODEL_FINAL_PATH}")

# =========================
# STEP 9 — EVALUATION
# =========================
print("\n[STEP 9] Evaluating best model...")

best_model = tf.keras.models.load_model(MODEL_BEST_PATH)
loss, acc = best_model.evaluate(val_generator)

print(f"✅ Validation Accuracy: {acc:.4f}")
print(f"✅ Validation Loss: {loss:.4f}")

# =========================
# STEP 10 — SINGLE IMAGE TESTING
# =========================
print("\n[STEP 10] Running inference (if test images exist)...")

if os.path.exists(TEST_DIR):
    test_images = [f for f in os.listdir(TEST_DIR)]

    dataset = np.ndarray(shape=(len(test_images), 200, 200, 3))

    for i, file_name in enumerate(test_images):
        try:
            img = cv2.imread(os.path.join(TEST_DIR, file_name))
            img_resize = cv2.resize(img, (200, 200))
            dataset[i] = np.array(img_resize) / 255.0
        except Exception as e:
            print("⚠ Error loading:", file_name, e)

    results = np.argmax(best_model.predict(dataset), axis=1)

    final_json = {file: classes_train[idx] for file, idx in zip(test_images, results)}

    pred_path = os.path.join(ROOT_DIR, 'prediction.json')
    with open(pred_path, 'w') as outfile:
        json.dump(final_json, outfile)

    print(f"✅ Predictions saved at: {pred_path}")
else:
    print("⚠ No test_imgs folder found — skipping inference.")

# =========================
# STEP 11 — TFLITE CONVERSION
# =========================
print("\n[STEP 11] Converting model to TFLite...")

model = tf.keras.models.load_model(MODEL_FINAL_PATH)

converter = tf.lite.TFLiteConverter.from_keras_model(model)
tflite_model = converter.convert()

model_tflite_path = os.path.join(ROOT_DIR, 'model.tflite')
with open(model_tflite_path, 'wb') as f:
    f.write(tflite_model)

converter.optimizations = [tf.lite.Optimize.OPTIMIZE_FOR_SIZE]
tflite_opt_model = converter.convert()

model_tflite_opt_path = os.path.join(ROOT_DIR, 'model_opt.tflite')
with open(model_tflite_opt_path, 'wb') as f:
    f.write(tflite_opt_model)

print(f"✅ TFLite model saved at: {model_tflite_path}")
print(f"✅ Optimized TFLite model saved at: {model_tflite_opt_path}")

print("\n================= ALL STEPS COMPLETED SUCCESSFULLY =================")