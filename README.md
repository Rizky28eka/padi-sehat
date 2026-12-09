<div align="right">

**English** · [Bahasa Indonesia](README.id.md)

</div>

# Padi Sehat: rice leaf disease detection from a photo, working offline

[![PyTorch](https://img.shields.io/badge/PyTorch-EE4C2C?style=flat-square&logo=pytorch&logoColor=white)](#tech-stack)
[![TensorFlow](https://img.shields.io/badge/TensorFlow-FF6F00?style=flat-square&logo=tensorflow&logoColor=white)](#tech-stack)
[![Kotlin](https://img.shields.io/badge/Kotlin-7F52FF?style=flat-square&logo=kotlin&logoColor=white)](#tech-stack)
[![Jetpack Compose](https://img.shields.io/badge/Jetpack_Compose-4285F4?style=flat-square&logo=jetpackcompose&logoColor=white)](#tech-stack)
[![SQLite](https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white)](#tech-stack)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)](#tech-stack)

Padi Sehat recognises rice diseases from a photo of a leaf, shows its confidence honestly, and gives first-step handling advice. The model runs **on the phone** because paddy fields often have no signal; when confidence is low the app does not guess, it asks for a new photo and offers a manual symptom guide. Built as a complete image-recognition thesis project: data, model, evaluation and app.

**Product form:** an AI pipeline (model training and evaluation), a mobile app for farmers and a small API that receives corrections and serves model versions.

## Table of contents

- [Background](#background)
- [Roles and permissions](#roles-and-permissions)
- [Features](#features)
- [Benefits](#benefits)
- [Design reference](#design-reference)
- [Architecture](#architecture)
- [Tech stack](#tech-stack)
- [Data model](#data-model)
- [Key flows](#key-flows)
- [Security and reliability](#security-and-reliability)
- [Testing](#testing)
- [Development phases](#development-phases)
- [Customization](#customization)
- [Status](#status)
- [Getting started](#getting-started)
- [Author](#author)

## Background

Farmers often recognise diseases such as blast, bacterial leaf blight and brown spot too late, so treatment is wrong or delayed, and extension workers are few. Students need an image-classification project that is honest: per-class evaluation, not a single accuracy number.

Rice diseases have distinctive visual symptoms and public datasets exist. A light model can run on cheap phones, and comparing architectures plus error analysis gives strong thesis material. Every metric in this project (accuracy, recall, latency, size) is something **to be measured**; none is claimed in advance.

## Roles and permissions

One client per installation, not multi-tenant. Roles are access control inside one organisation (for example a farmers' group or a research programme), enforced on the server. Hiding a menu in the app is never the control.

| Role | Who | Can | Cannot |
| --- | --- | --- | --- |
| **Farmer** | The person who photographs leaves | Take photos, see results and disease cards, keep history per plot, add notes, submit a correction and consent to share a corrected photo | See other farmers' history, edit disease cards, change the model or threshold |
| **Extension worker** | A field extension officer | Review corrections, accept or reject them with a reason, edit disease-card text and references, see the diagnosis list of the farmers assigned to them | Release a model, change the confidence threshold, manage users |
| **Admin** | The person who runs the installation (the student or the client) | Manage users and assignments, approve and release model versions, roll back, set the confidence threshold, export training data, read the audit log | Delete the audit log or alter a diagnosis already made |

Sensitive actions (accept a correction into training data, release or roll back a model, change the threshold, export data) require the admin or extension worker role and are written to the audit log with who, what, why and when.

## Features

**Disease recognition**
- Guided photo capture (distance, light, one leaf) and a quality check (blur, too dark, no leaf found) before inference; a poor photo gets a specific hint, such as "move closer" or "more light".
- Top three guesses with scores; a confidence threshold decides a "not sure" result with no disease name. A healthy leaf is a class of its own, so "healthy" is a result and not an absence of one.
- A photo of something that is not a rice leaf should end in "not sure" or "no leaf found", not in a disease name; this behaviour is measured with out-of-distribution test photos.
- Visual explanation (Grad-CAM) marking the leaf regions that influenced the decision.
- A path without AI: a symptom guide as a question tree (colour, spot shape, position) that still works if the model fails to load or the user declines the camera.

**Handling and history**
- Disease cards: symptoms, common causes and first-step handling from recorded references. The app gives no pesticide dose or brand, and each card cites its source.
- Diagnosis history per plot, with the farmer's notes, date, location label and photos; history is kept on the phone and syncs when a network is available.
- A farmer can correct a result; a correction enters a retraining queue only after an extension worker reviews it and the farmer has agreed to share the photo.
- A repeat photo of the same plot can be compared with earlier ones to see whether symptoms are spreading, as notes and photos side by side, not as an automatic claim.

**Offline and sync**
- Everything needed to diagnose lives on the phone: the model, the disease cards and the symptom guide; no feature of recognition needs a network.
- Sync is a queue of corrections and history; each entry has a unique id, so a repeated upload never duplicates it.
- A new model version is downloaded only on Wi-Fi unless the user allows mobile data, verified against a checksum before use, and the previous version stays installed until the new one loads successfully.
- If a model fails to load, the app falls back to the previous version, then to the symptom guide only, and says so.

**Training and evaluation (for the thesis)**
- Data split by photo source so training and test data do not leak, and near-duplicate photos are grouped before splitting.
- Comparison of several light architectures with precision, recall and F1 per class and a confusion matrix.
- Robustness tests: blurred photos, low light, backgrounds different from the training data.
- Quantization and measurement of size, latency and accuracy drop, and a check that the phone model gives equivalent outputs to the original.
- Every run is recorded in MLflow with its configuration and seed so it can be repeated.

**Model management**
- Model versions with an evaluation record; only an approved version can be released, and a release can be rolled back.
- The confidence threshold is configuration on the server and can change without updating the app.
- A data card records the sources and licences of every dataset used; data without a known licence is not used.

**Thesis documentation pack:** a data card (dataset sources and licences), training protocol, evaluation tables and error analysis.

## Benefits

**For the student (thesis author):** a complete image-classification project with honest evaluation and an app that works in the field.

**For end users:** a fast disease guess without internet, with uncertainty acknowledged and a manual path when the model hesitates.

## Design reference

Follows `../../refrensi-design/mobile/mobile-furnivo-furniture-store.png`. What the image shows: a welcome screen with a full-bleed photo on a pastel green background, a big title and a wide white button ("Explore"); a "Discover products" catalogue with a bold title, search and filter icons, category chips (the active one black), two-column product cards on white with a round black arrow button and colour dots; a floating pill-shaped bottom bar; and a detail screen with the price at top left, a large photo, a thumbnail row, a grey description and a wide black pill button ("Add to cart"). What is borrowed: the pastel green background that fits the rice theme; camera and result screens with one wide black pill button ("Save diagnosis"); a two-column disease-card catalogue with category chips (fungal, bacterial, pest, healthy) and round arrow buttons; a disease detail screen with a large photo, example-symptom thumbnails and a description; a floating pill bottom bar with Scan, Diseases, History and Profile. A style reference, not a copy.

## Architecture

```mermaid
flowchart LR
    A["Photo"] --> B["Quality check"] --> C["TFLite model<br/>on the phone"]
    C --> D["Result + Grad-CAM"]
    C -- "unsure" --> E["Symptom guide"]
    D --> F["Room (SQLite)"] -- "sync" --> G["FastAPI"] --> H[("PostgreSQL")]
    H -- "reviewed corrections" --> I["Retraining<br/>PyTorch + MLflow"]
    I -- "new model version" --> G
```

## Tech stack

The model must run on cheap Android phones with no network, while training needs the Python research ecosystem.

| Layer | Technology | Why |
| --- | --- | --- |
| Training | PyTorch with MobileNetV3 and EfficientNet-Lite as a comparison | Light architectures that fit phones and are easy to compare. |
| Experiments | MLflow | Every run is recorded and repeatable. |
| Model explanation | Grad-CAM | Shows which image regions the model used. |
| Model format | Exported TensorFlow Lite, int8 quantization | Small size and fast on a phone CPU. |
| App | Kotlin with Jetpack Compose | Direct camera access and local inference, small app size. |
| Local storage | Room (SQLite) | History and sync queue available offline. |
| Backend | Python with FastAPI | Receives corrections and serves new models; same language as training. |
| Database | PostgreSQL, one database per client | History, corrections and model versions. Not multi-tenant. |

## Data model

User, Assignment, Plot, Photo, Diagnosis, Guess, Correction, ConsentRecord, DiseaseCard, Reference, ModelVersion, ModelEvaluation, TrainingData, DataSource, Configuration, AuditLog.

## Key flows

- **Diagnosis:** take a photo, check quality (retake if poor), infer; if the score is above the threshold show the result, otherwise show "not sure" and offer the symptom guide; save to history; sync. If the model cannot load, go straight to the symptom guide.
- **Correction:** `submitted`, `under review` by an extension worker, `accepted` or `rejected` with a reason, then `added to training data` (only with the farmer's consent).
- **Model:** `trained`, `evaluated`, `approved`, `released`, with a `rolled back` branch; on the phone `downloaded`, `verified`, `active`, with the previous version kept until the new one loads.
- **Sync:** `queued`, `sent`, `acknowledged`; a duplicate upload is ignored by its id.

## Security and reliability

- Photos are processed on the phone; only photos the farmer corrected and agreed to share are sent to the server.
- Model output is validated against a schema; the model is never the only path, and no pesticide advice is generated by a model.
- No personal data goes to third-party AI services, and none to free-tier AI services.
- Model releases are signed and reversible; the confidence threshold can change without updating the app.
- Access control is checked on the server for every request; the audit log is append-only.
- Daily database backup with a tested restore.

## Testing

- Per-class evaluation on a source-separated test set; the numbers are reported as measured and none exists yet.
- Robustness tests (blur, dark, unfamiliar background) and out-of-distribution photos (not a rice leaf).
- Output equivalence between the original model and the quantized phone model.
- Latency and memory on a low-end phone, and behaviour when the model fails to load.
- Offline sync tests: a dropped connection mid-upload and a repeated upload.
- Permission tests for every role against every sensitive endpoint.
- Tests that a rolled-back model really is the one served.

## Development phases

1. Collect and clean the dataset, train a base model and fix the evaluation.
2. Compare architectures, quantize and analyse errors.
3. Mobile app with local inference and the symptom guide.
4. Sync, corrections and retraining.

## Customization

The disease list, confidence threshold, disease-card text, name, logo and colours, through configuration. One client per installation, not multi-tenant.

## Status

The project skeleton is installed: a FastAPI service (`backend/`) with a health endpoint, a training-pipeline skeleton (`training/`: configuration loader and tests, heavy dependencies as optional extras), an Android project (`android/`, Kotlin, Jetpack Compose) with a placeholder screen, passing starter tests and lint for the Python parts, and CI. **The Android app has not been built or tested on the author's machine because the Android SDK is not installed there;** the CI job builds it. Features are not implemented yet, and no dataset, model or accuracy figure exists.

## Getting started

### Requirements

- Python 3.11+ (backend and training skeleton)
- JDK 17+ and the Android SDK (Android app, optional for the Python parts)

### 1. Backend (API)

Tested from a clean copy.

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env       # fill in values; never commit .env
uvicorn app.main:app --reload   # http://127.0.0.1:8000  (health check: /health)
```

### 2. Training skeleton

Tested from a clean copy. The training extras (PyTorch, MLflow, and so on) are large and are installed only when needed: `pip install -e ".[train]"`.

```bash
cd training
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

### 3. Android app

Not built or tested on this machine (no Android SDK). With the SDK installed:

```bash
cd android
./gradlew assembleDebug
```

### Tests

```bash
cd backend && ruff check . && pytest
cd training && ruff check . && pytest
```

### Deployment

Run the API with Uvicorn behind Nginx with a PostgreSQL database. Containerisation is done by hand on the VPS and is not part of this repository.

## Author

**Rizky Eka Haryadi**  
[GitHub](https://github.com/Rizky28eka) · [LinkedIn](https://www.linkedin.com/in/rizky28eka/) · [Portfolio](https://heyeka.io)
