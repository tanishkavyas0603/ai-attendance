<div align="center">

# SnapClass: An AI-Powered Multimodal Classroom Attendance Management System Using Facial and Speaker Recognition

**A Project Report submitted in partial fulfillment of the requirement**  
**for the award of degree of**  
**Master of Technology**  
**in Artificial Intelligence and Data Science**  
**Session: 2025-26**

<br>

**Submitted By:**  
`<Student Name>`  
`<Roll Number>`

<br>

**Supervised By:**  
`<Dr. BBB, Designation, SDSF, DAVV>`

<br>

**School of Data Science and Forecasting**  
**Devi Ahilya Vishwavidyalaya,**  
**Indore, MP**

</div>

---

## Certificate of Originality

I, `<Student_Name>`, hereby declare that this report, titled **SnapClass: An AI-Powered Multimodal Classroom Attendance Management System Using Facial and Speaker Recognition**, is based on original work conducted by me under the supervision of `<Supervisor Name>`, `<Designation>`. I have not plagiarized any material and have cited all sources of information properly according to the required style guide.

All publications arising from this work are duly acknowledged, and I have obtained all necessary permissions from the copyright holders for any included material. I also confirm that this report has not been previously submitted for any degree at any other university.

I understand that submitting any false or misleading information in this subject will be considered a violation of academic integrity and may result in failing the course. I acknowledge my responsibility to uphold academic honesty and will ensure the accuracy of all information I submit.

<br>

**Sign with date:** ______________________  
`<Student_Name>`  
`<Roll_Number>`

---

## Certificate by Supervisor

I, `<Supervisor_name>`, confirm that `<Student_Name>` completed the report titled **SnapClass: An AI-Powered Multimodal Classroom Attendance Management System Using Facial and Speaker Recognition** as part of his/her studies in the **Master of Technology in Artificial Intelligence and Data Science** at the School of Data Science and Forecasting, DAVV under my supervision and the submitted report is based on his/her original work and writing.

Throughout the project, I provided guidance on research methods, analysis, and writing, and reviewed the final report before its submission.

<br>

<div align="right">

**Sign with date:** ______________________  
`<Supervisor_Name>`

</div>

---

## Certificate of Completion

Certified that `[Student Name]`, with roll number `[Roll Number]`, a student at the School of Data Science and Forecasting at DAVV, successfully completed the project titled **“SnapClass: An AI-Powered Multimodal Classroom Attendance Management System Using Facial and Speaker Recognition”** from `[Start Date]` to `[End Date]`.

I wish `[Him/Her]` all the best in `[His/Her]` future endeavors.

<br>

**Sign with date:** ______________________  
`<Authority Name>`  
`<Designation>`

---

## Executive Summary

**Area of Work:** This project lies at the intersection of Applied Computer Vision, Speech and Speaker Recognition, and Full-Stack AI Web Application Engineering. Specifically, it investigates how lightweight deep metric-learning embeddings for human faces and voices can be integrated into an interactive cloud-backed web platform to automate academic attendance workflows.

**Description of Work:** The project implements **SnapClass**, an end-to-end multimodal AI classroom attendance system built in Python using Streamlit for the web interface and Supabase (PostgreSQL via PostgREST) for persistent cloud storage. The system provides separate role-based portals for teachers and students. Teachers authenticate via `bcrypt`-hashed credentials, create and manage subjects, generate shareable enrollment links and QR codes (`segno`), and mark attendance using either classroom photographs or classroom audio recordings. For visual attendance, the facial recognition pipeline (`src/pipelines/face_pipeline.py`) extracts 128-dimensional face descriptors using `dlib`'s frontal face detector, 68-point facial landmark shape predictor, and deep residual face recognition model (`face_recognition_models`), classifies faces using a balanced linear Support Vector Machine (`sklearn.svm.SVC`), and verifies identity with an $L_2$ Euclidean distance threshold of $0.6$. For audio-based attendance, the voice pipeline (`src/pipelines/voice_pipeline.py`) resamples classroom recordings to 16 kHz (`librosa`), performs energy-based Voice Activity Detection (`librosa.effects.split` with `top_db=30` and a 0.5-second minimum segment duration), extracts 256-dimensional speaker embeddings (`d-vectors`) using `resemblyzer`'s `VoiceEncoder`, and matches each utterance against enrolled students' voice profiles using a dot-product similarity threshold of $0.65$. Before committing records to the `attendance_logs` table, teachers review predicted results in an interactive confirmation dialog, preserving human-in-the-loop oversight. Students log in contactlessly using live camera Face ID, self-enroll via subject codes or QR deep links (`/?join-code=<subject_code>`), and monitor per-subject attendance statistics.

**Details of the Concerned Workplace/Institution:** The work was carried out at the **School of Data Science and Forecasting (SDSF), Devi Ahilya Vishwavidyalaya (DAVV), Indore, Madhya Pradesh**, as part of the M.Tech. (Artificial Intelligence and Data Science) curriculum for Session 2025–26. The system is designed directly around university lecture-hall workflows, multi-section courses, and institutional attendance reporting requirements.

**Objective:** The primary objective is to replace slow, error-prone manual roll calls with a fast, contactless, dual-modality AI attendance workflow that supports multi-photo classroom scanning, bulk voice roll-call processing, QR-based course onboarding, and structured CSV reporting.

**Relevance:** Traditional roll-call attendance consumes valuable instructional time in university classrooms and remains vulnerable to proxy attendance and clerical transcription errors. Hardware-intensive biometric kiosks (such as fingerprint or RFID terminals) require dedicated infrastructure and still create queues at classroom doors. By leveraging standard webcams, smartphones, and microphones already available to faculty and students, SnapClass demonstrates a practical, zero-hardware-cost deployment of multimodal AI biometrics for academic institutions, directly aligning with real-world Data Science and AI engineering practice.

---

## Index

| S.No. | Points | Page Number |
| :---: | :--- | :---: |
| 1 | Domain of Project | — |
| 2 | Utility of work done | — |
| 3 | Objectives | — |
| 4 | Technical Description | — |
| 5 | Methodology | — |
| 6 | Outcomes | — |
| 7 | Knowledge/Skill Improvement | — |
| 8 | Applications | — |
| 9 | Conclusions | — |
| 10 | Limitations | — |
| 11 | Future Directions | — |
| 12 | References | — |
| — | Annexures | — |

---

## 1. Domain of Project

SnapClass operates across four interconnected domains of Artificial Intelligence and Software Engineering:

1. **Computer Vision & Biometric Facial Recognition:** Automated detection of multiple human faces in unconstrained classroom photographs, geometric alignment via facial landmarks, and extraction of discriminative 128-dimensional metric embeddings for multi-class identity verification.
2. **Speech Processing & Speaker Recognition:** Acoustic signal preprocessing, silence/non-speech segmentation (Voice Activity Detection), and text-independent speaker embedding extraction (`d-vectors`) for identifying enrolled students from classroom roll-call audio.
3. **Supervised Machine Learning & Similarity Metric Learning:** Hybrid classification combining a balanced Linear Support Vector Machine (`SVC`) with distance-bounded verification ($L_2$ norm for faces, cosine/dot-product similarity for normalized voice vectors) to support open-set rejection of unrecognized individuals.
4. **Full-Stack Cloud Web Systems:** Rapid interactive UI development in Python (`Streamlit`), relational database modeling and RESTful persistence (`Supabase` / PostgreSQL), cryptographic password hashing (`bcrypt`), and QR-code-driven deep-link onboarding (`segno`).

---

## 2. Utility of Work Done

Manual attendance tracking in university courses introduces administrative overhead and operational inaccuracies. SnapClass provides tangible utility across multiple stakeholders:

- **Time Savings for Faculty:** Instead of calling out names sequentially for 40–100+ students, a teacher captures one or more classroom photographs (or records a short audio clip of students saying *"I am present"*) and obtains a complete attendance summary in seconds.
- **Zero Additional Hardware Cost:** Unlike RFID card readers or wall-mounted fingerprint scanners, SnapClass runs in a standard web browser using existing laptop webcams, classroom cameras, or uploaded smartphone photos.
- **Contactless & Dual-Modality Flexibility:** When lighting or seating occlusion makes facial capture difficult (or in hybrid/audio sessions), teachers can fall back to the Voice Attendance modality, and vice versa.
- **Frictionless Student Onboarding:** Students do not remember passwords; they register once with a webcam photo (and optional voice sample) and subsequently log in using Face ID, joining courses in one click via QR codes or subject codes.
- **Human-in-the-Loop Verification & Auditability:** Every AI prediction passes through a review table (`Discard` vs. `Confirm & Save`) before database insertion, and teachers can export both enrolled student rosters (`<subject_code>_students.csv`) and session attendance summaries (`attendance_records.csv`) as CSV files.

---

## 3. Objectives

The specific technical and functional objectives of this project are:

1. **Design a Role-Separated Web Application:** Build clean, responsive **Teacher** and **Student** portals under a unified entry point (`app.py`) with persistent session state management.
2. **Implement Passwordless Student Face ID & Multimodal Enrollment:** Enable students to enroll using a live camera snapshot (128-D face embedding) and an optional voice sample (256-D voice embedding), and authenticate subsequently via Face ID.
3. **Implement Multi-Photo Classroom Face Attendance:** Allow teachers to capture or upload multiple classroom photographs per session, detect all visible faces, match them against enrolled students, and aggregate detections across photos.
4. **Implement Bulk Classroom Voice Attendance:** Allow teachers to record a single classroom audio clip, automatically split it into speech segments, and match speakers against enrolled students' stored voice embeddings.
5. **Streamline Course Management & Enrollment:** Support subject creation, QR-code and deep-link sharing (`?join-code=...`), manual join-code enrollment, and unenrollment.
6. **Provide Persistent Cloud Storage & Analytics:** Store teacher accounts, student embeddings, enrollments, and timestamped attendance logs in Supabase, with subject-level metrics, filtering, and CSV exports.

---

## 4. Technical Description

### 4.1 Technology Stack

The project dependencies defined in `requirements.txt` and runtime modules are organized as follows:

| Layer | Technology / Library | Purpose in SnapClass |
| :--- | :--- | :--- |
| **Web Frontend & Runtime** | `streamlit` | Multi-screen UI, session state, camera/audio inputs, modal `@st.dialog` workflows, CSS theming |
| **Face Detection & Embeddings** | `dlib-bin`, `face_recognition_models` | HOG frontal face detector, 68-landmark shape predictor, 128-D ResNet face descriptor |
| **Face Classification** | `scikit-learn` (`SVC`), `numpy` | Linear SVM (`class_weight='balanced'`) and Euclidean norm verification |
| **Voice Processing & Speaker ID** | `resemblyzer`, `librosa` | 16 kHz audio loading, `top_db=30` speech segmentation, `VoiceEncoder` 256-D `d-vectors` |
| **Database & Backend** | `supabase` (PostgREST client) | Cloud PostgreSQL CRUD operations and relational joins (`teachers`, `students`, `subjects`, `subject_students`, `attendance_logs`) |
| **Security & Secrets** | `bcrypt`, `st.secrets` | Salted password hashing for teacher authentication; TOML-based credential management |
| **Data & Utilities** | `pandas`, `pillow`, `segno` | Attendance summary aggregation, CSV export, image array conversion, PNG QR code generation |

### 4.2 System Architecture

SnapClass follows a modular four-tier Python architecture under `src/`, orchestrated by `app.py`:

```mermaid
flowchart TD
    U["User Browser (Teacher / Student)"] --> APP["app.py Entry Point & Query Router"]
    APP --> HS["src/screens/home_screen.py"]
    APP --> TS["src/screens/teacher_screen.py"]
    APP --> SS["src/screens/student_screen.py"]

    TS --> COMP["src/components/ (Dialogs, Cards, Header/Footer)"]
    SS --> COMP

    TS --> FP["src/pipelines/face_pipeline.py (dlib + SVC)"]
    SS --> FP
    COMP --> VP["src/pipelines/voice_pipeline.py (librosa + Resemblyzer)"]
    SS --> VP

    TS --> DB["src/database/db.py (CRUD & bcrypt)"]
    SS --> DB
    COMP --> DB
    FP --> DB

    DB --> CFG["src/database/config.py (Supabase Client)"]
    CFG --> SUPA["Supabase Cloud (PostgreSQL + PostgREST)"]
```

### 4.3 Module-by-Module Breakdown

1. **Entry Point (`app.py`):**
   - Configures page title (`SnapClass - Making Attendance faster using AI`) and icon.
   - Routes `st.session_state['login_type']` across `None` (`home_screen()`), `'teacher'` (`teacher_screen()`), and `'student'` (`student_screen()`).
   - Intercepts `?join-code=<CODE>` URL query parameters to redirect students directly into `auto_enroll_dialog(join_code)` after Face ID login.

2. **UI & Styling (`src/ui/base_layout.py`, `src/components/header.py`, `footer.py`, `subject_card.py`):**
   - Injects custom CSS using `Plus Jakarta Sans` and `Inter` typography, styled primary/secondary/tertiary action buttons, and reusable `subject_card()` components displaying metrics and action callbacks.

3. **Teacher Portal (`src/screens/teacher_screen.py`):**
   - **Authentication:** `teacher_screen_login()` and `teacher_screen_register()` validate inputs, enforce unique usernames (`check_teacher_exists`), and store `bcrypt`-hashed passwords (`create_teacher`).
   - **Take Attendance Tab (`teacher_tab_take_attendance`):** Lets teachers select a subject, inspect enrolled students (`enrolled_students_dialog`), capture/upload multiple classroom photos (`add_photos_dialog`), run **Face Analysis**, or launch **Voice Attendance** (`voice_attendance_dialog`).
   - **Manage Subjects Tab (`teacher_tab_manage_subjects`):** Displays teacher subjects with student and class counts, creates new subjects (`create_subject_dialog`), and generates shareable join links and QR codes (`share_subject_dialog`).
   - **Attendance Records Tab (`teacher_tab_attendance_records`):** Aggregates `attendance_logs` by timestamp and subject (`Present_Count / Total_Count`), supports subject filtering, and exports `attendance_records.csv`.

4. **Student Portal (`src/screens/student_screen.py`):**
   - **Face ID Login & Registration:** Captures a live webcam frame (`st.camera_input`). If a single face is detected and recognized, logs the student in immediately. If unrecognized (`show_registration = True`), presents an inline registration card capturing name, face embedding, and an optional voice recording (`st.audio_input`).
   - **Student Dashboard (`student_dashboard`):** Displays enrolled subjects with `Total` vs. `Attended` counts, supports joining via code (`dialog_enroll.py`) or QR link (`dialog_auto_enroll.py`), and allows self-unenrollment.

5. **Database Layer (`src/database/config.py`, `src/database/db.py`):**
   - Initializes the Supabase client using `st.secrets["SUPABASE_URL"]` and `st.secrets["SUPABASE_KEY"]`.
   - Encapsulates all table queries and PostgREST nested joins across five relational tables: `teachers`, `students`, `subjects`, `subject_students`, and `attendance_logs`.

### 4.4 Database Entity-Relationship Design

```mermaid
erDiagram
    TEACHERS ||--o{ SUBJECTS : teaches
    STUDENTS ||--o{ SUBJECT_STUDENTS : enrolls
    SUBJECTS ||--o{ SUBJECT_STUDENTS : contains
    STUDENTS ||--o{ ATTENDANCE_LOGS : has
    SUBJECTS ||--o{ ATTENDANCE_LOGS : logs

    TEACHERS {
        bigint teacher_id PK
        text username UK
        text password
        text name
    }
    STUDENTS {
        bigint student_id PK
        text name
        jsonb face_embedding
        jsonb voice_embedding
    }
    SUBJECTS {
        bigint subject_id PK
        text subject_code UK
        text name
        text section
        bigint teacher_id FK
    }
    SUBJECT_STUDENTS {
        bigint id PK
        bigint student_id FK
        bigint subject_id FK
    }
    ATTENDANCE_LOGS {
        bigint id PK
        bigint student_id FK
        bigint subject_id FK
        timestamptz timestamp
        boolean is_present
    }
```

---

## 5. Methodology

The implementation methodology consists of two core AI inference pipelines paired with a human-verified persistence workflow.

### 5.1 Facial Recognition & Attendance Pipeline (`src/pipelines/face_pipeline.py`)

```mermaid
flowchart LR
    IMG["Classroom / Webcam Image"] --> RGB["RGB NumPy Array"]
    RGB --> DET["dlib Frontal Face Detector"]
    DET --> LM["68-Point Shape Predictor"]
    LM --> RES["ResNet Face Recognition Model (128-D Vector)"]
    RES --> SVM["Linear SVC Classifier"]
    SVM --> DIST["L2 Norm Check vs Stored Embedding (<= 0.6)"]
    DIST --> RES_OUT["Identified Student IDs"]
```

1. **Model Caching (`load_dlib_models`):** Decorated with `@st.cache_resource` so `dlib.get_frontal_face_detector()`, `shape_predictor` (68-point facial landmark model), and `face_recognition_model_v1` (29-layer ResNet metric network) are loaded once per server lifecycle.
2. **Feature Extraction (`get_face_embeddings`):** For an RGB image array `image_np`, `detector(image_np, 1)` upsamples the image once to locate bounding boxes, `sp(image_np, face)` aligns facial landmarks, and `facerec.compute_face_descriptor(image_np, shape, 1)` outputs a 128-dimensional embedding vector per face.
3. **Classifier Training (`get_trained_model` & `train_classifier`):** Fetches all student records with non-null `face_embedding` vectors from Supabase and fits `SVC(kernel='linear', probability=True, class_weight='balanced')` over `(X, y)`. Whenever a new student registers, `train_classifier()` clears `@st.cache_resource` and retrains the SVM in memory.
4. **Prediction & Open-Set Verification (`predict_attendance`):**
   - Extracts all face embeddings present in a classroom photo.
   - If two or more enrolled classes exist, predicts the candidate `student_id` via `clf.predict([encoding])[0]` (if only one student exists in the DB, assigns that ID as candidate).
   - Computes the Euclidean ($L_2$) distance between the query encoding and the candidate's stored embedding:
     $$d = \|\mathbf{e}_{\text{stored}} - \mathbf{e}_{\text{query}}\|_2$$
   - Marks the student present only if $d \le 0.6$ (`resemblance_threshold = 0.6`), filtering out unrecognized faces or false positives.
   - Across multiple uploaded/captured classroom photos in `teacher_tab_take_attendance`, detections are unioned (`all_detected_ids.setdefault(student_id, []).append(f"Photo {idx+1}")`), and any enrolled student not detected is logged with `is_present = False`.

### 5.2 Voice Recognition & Bulk Audio Pipeline (`src/pipelines/voice_pipeline.py`)

```mermaid
flowchart LR
    AUD["Classroom Audio Bytes"] --> LIB["librosa.load (16 kHz Mono)"]
    LIB --> VAD["librosa.effects.split (top_db=30, len >= 0.5s)"]
    VAD --> PREP["resemblyzer.preprocess_wav"]
    PREP --> ENC["VoiceEncoder (256-D d-vector)"]
    ENC --> DOT["Dot-Product Similarity vs Enrolled Voice Dict (>= 0.65)"]
    DOT --> OUT["Matched Student IDs & Scores"]
```

1. **Enrollment Embedding (`get_voice_embedding`):** Audio recorded via `st.audio_input` is decoded in memory with `librosa.load(io.BytesIO(audio_bytes), sr=16000)`, normalized/trimmed via `resemblyzer.preprocess_wav`, and converted into a 256-dimensional `d-vector` embedding via `VoiceEncoder().embed_utterance(wav)`.
2. **Bulk Multi-Speaker Segmentation (`process_bulk_audio`):**
   - Loads classroom roll-call audio at 16 kHz.
   - Splits non-silent speech intervals using `librosa.effects.split(audio, top_db=30)`.
   - Discards transient noise bursts shorter than $0.5\text{ s}$ (`(end - start) < sr * 0.5`).
   - Encodes each valid speech segment independently using `VoiceEncoder`.
3. **Speaker Identification (`identify_speaker`):** Computes the dot-product similarity (equivalent to cosine similarity for $L_2$-normalized `resemblyzer` embeddings) against every enrolled student in the selected subject who has a stored `voice_embedding`:
   $$s_i = \mathbf{v}_{\text{utterance}} \cdot \mathbf{v}_{i}$$
   Assigns the segment to the highest-scoring student `best_sid` if $s_{\text{best}} \ge 0.65$ (`threshold = 0.65`), retaining the maximum confidence score per student across all segments.

### 5.3 Authentication, QR Onboarding, and Attendance Logging Workflow

```mermaid
sequenceDiagram
    actor T as Teacher
    actor S as Student
    participant UI as Streamlit App
    participant AI as Face/Voice Pipelines
    participant DB as Supabase PostgreSQL

    T->>UI: Register / Login (bcrypt)
    T->>UI: Create Subject (code, name, section)
    UI->>DB: INSERT into subjects
    T->>UI: Open Share Class Link (QR via segno)
    UI-->>S: Share URL /?join-code=CODE

    S->>UI: Open Student Portal (Webcam Face ID)
    UI->>AI: get_face_embeddings + predict_attendance
    alt Recognized Student
        AI-->>UI: Matched student_id (d <= 0.6)
    else New Student
        S->>UI: Enter Name + Optional Voice Clip
        UI->>DB: INSERT into students (face + voice embeddings)
    end
    S->>UI: Confirm Auto-Enroll
    UI->>DB: INSERT into subject_students

    T->>UI: Upload Classroom Photos or Record Audio
    UI->>AI: Run Face Analysis / Bulk Voice Analysis
    AI-->>T: Review Table (Present / Absent)
    T->>UI: Click Confirm and Save
    UI->>DB: INSERT batch into attendance_logs
```

---

## 6. Outcomes

The completed SnapClass application delivers the following verified functional outcomes:

1. **Dual-Portal Interactive Web Application:** Functional landing, teacher, and student flows served cleanly via Streamlit (`app.py`), with consistent visual design (`src/ui/base_layout.py`) and responsive modal dialogs.
2. **Secure Teacher Account & Course Management:** Teachers can register, log in with `bcrypt`-hashed password verification, create subjects, inspect enrolled student lists with Face ID / Voice Profile readiness indicators, and download student rosters (`<subject_code>_students.csv`).
3. **Contactless Student Face ID & Self-Enrollment:** Students can register using webcam capture + optional microphone voice enrollment, authenticate via live Face ID, join classes via subject codes or QR-encoded deep links, and view per-subject attendance counts (`Total` vs. `Attended`).
4. **Multimodal AI Attendance Execution:**
   - **Face Attendance:** Multi-photo batch scanning (`Camera` or `Upload photos`) aggregating recognized students across multiple angles/frames of a classroom.
   - **Voice Attendance:** Bulk classroom audio segmentation (`top_db=30`, $\ge 0.5\text{ s}$) and speaker matching against enrolled voice embeddings.
5. **Auditable Attendance Records & CSV Export:** Human-in-the-loop confirmation before writing `attendance_logs`, followed by session-grouped attendance tables, subject filtering, and one-click CSV export (`attendance_records.csv`).

---

## 7. Knowledge / Skill Improvement

Developing SnapClass strengthened practical engineering and applied AI competencies in several key areas:

- **Applied Metric Learning:** Understanding how high-dimensional biometric representations (128-D ResNet face descriptors and 256-D speaker `d-vectors`) enable identity verification and open-set rejection using distance and similarity thresholds rather than closed-set softmax alone.
- **Audio Signal Processing:** Practical experience handling sample-rate standardization (16 kHz), in-memory `BytesIO` audio decoding with `librosa`, energy-based silence trimming (`top_db`), and segment-level speaker matching.
- **Full-Stack ML Deployment in Python:** Bridging ML inference pipelines with reactive UI state (`st.session_state`, `@st.cache_resource` model caching, `@st.dialog` workflows) without re-loading heavy models on every user interaction.
- **Cloud Relational Data Modeling:** Designing normalized schemas with foreign-key constraints (`teachers`, `subjects`, `students`, `subject_students`, `attendance_logs`), embedding storage via `JSONB`, and PostgREST nested resource queries in Supabase.
- **Secure Credential & Auth Practices:** Implementing `bcrypt` password hashing and separating runtime secrets (`.streamlit/secrets.toml`) from application source code.

---

## 8. Applications

Beyond standard university lectures, the architecture of SnapClass is applicable to:

1. **Schools, Colleges, and Coaching Institutes:** Automated daily attendance for large lecture halls, laboratory batches, and tutorial sections.
2. **Corporate Training & Seminars:** Rapid check-in for workshops, conferences, and continuing-education sessions via group photo capture or QR onboarding.
3. **Hybrid & Remote Classrooms:** Voice-based speaker verification for oral roll-calls or remote audio participation checks.
4. **Examination & Lab Access Verification:** Contactless Face ID identity checks prior to lab entry or proctored assessment check-in.

---

## 9. Conclusions

SnapClass demonstrates that multimodal Artificial Intelligence—combining computer vision (`dlib` + `SVC`) and acoustic speaker recognition (`resemblyzer` + `librosa`)—can meaningfully modernize classroom attendance without specialized biometric hardware. By pairing fast embedding-based inference with a structured Supabase backend, QR-code course onboarding, and human-in-the-loop review before persisting records, the system balances automation speed with administrative control. The modular separation across screens, dialogs, AI pipelines, and database helpers makes the codebase maintainable and extensible for future institutional deployment.

---

## 10. Limitations

Based on the current implementation, several technical and operational limitations exist:

1. **Frontal Face & Lighting Sensitivity (`dlib` HOG Detector):** `dlib.get_frontal_face_detector()` is lightweight and CPU-friendly, but detection recall drops under poor classroom lighting, extreme head poses, partial facial occlusions (masks/hands), or very small distant faces in wide-angle photos.
2. **Single Reference Embedding per Student:** In `face_pipeline.py`, each student stores one `face_embedding`, and `predict_attendance()` compares against `X_train[y_train.index(predicted_id)]`. Variations in hairstyle, glasses, or aging cannot be represented by multi-sample centroids without schema updates.
3. **Overlapping Speech & Background Noise in Voice Mode:** `librosa.effects.split(..., top_db=30)` segments audio by energy silence; if multiple students speak simultaneously or classroom ambient noise is high, segments may merge or fall below the `0.65` similarity threshold.
4. **No Liveness / Anti-Spoofing Check:** Neither the Student Face ID login nor classroom photo scan performs blink/depth/passive liveness detection, meaning a printed photograph or screen replay could theoretically trigger a match if presented to the camera.
5. **In-Memory Classifier Scaling:** `get_trained_model()` fetches all student embeddings from Supabase and fits an SVM in Streamlit's process memory (`@st.cache_resource`), which works well for departmental/campus cohorts but would require vector indexing at massive scale.
6. **External Database & Secret Prerequisites:** The application requires manual creation of the five Supabase tables (with appropriate Row Level Security policies) and configuration of `SUPABASE_URL` / `SUPABASE_KEY` before first run.

---

## 11. Future Directions

To evolve SnapClass into a production-grade institutional platform, the following enhancements are recommended:

1. **Modern Deep Face Detectors & ArcFace Embeddings:** Replace the HOG detector with **RetinaFace** or **MTCNN** for improved small-face and angled-face recall in crowded lecture halls, and upgrade embeddings to **ArcFace / InsightFace** for higher discriminative accuracy.
2. **Multi-Sample Enrollment & Centroid Averaging:** Store multiple facial angles and voice utterances per student and match against normalized embedding centroids or k-NN prototypes.
3. **Vector Similarity Search with `pgvector`:** Migrate embedding matching from in-memory `SVC` loops to native PostgreSQL **`pgvector`** indexed similarity queries inside Supabase for sub-linear scaling across thousands of students.
4. **Overlapping-Speech Speaker Diarization:** Integrate neural speaker diarization (e.g., `pyannote.audio`) to separate overlapping voices during noisy classroom roll calls.
5. **Anti-Spoofing & Liveness Detection:** Add passive face anti-spoofing or challenge-response (blink/head-turn) verification during Student Face ID login.
6. **Scheduled Reports & LMS Integration:** Add automated low-attendance alerts, role-based Supabase Auth/JWT enforcement with strict RLS policies, and synchronization with institutional ERP/LMS platforms (e.g., Moodle or Google Classroom).

---

## 12. References

1. King, D. E. (2009). *Dlib-ml: A Machine Learning Toolkit*. Journal of Machine Learning Research (JMLR), 10, 1755–1758.
2. He, K., Zhang, X., Ren, S., & Sun, J. (2016). *Deep Residual Learning for Image Recognition*. Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR).
3. Schroff, F., Kalenichenko, D., & Philbin, J. (2015). *FaceNet: A Unified Embedding for Face Recognition and Clustering*. Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR).
4. Geitgey, A. *face_recognition_models: Trained models for dlib face recognition and 68-point facial landmark prediction*. GitHub Repository: `https://github.com/ageitgey/face_recognition_models`.
5. Wan, L., Wang, Q., Papir, A., & Moreno, I. L. (2018). *Generalized End-to-End Loss for Speaker Verification*. IEEE International Conference on Acoustics, Speech and Signal Processing (ICASSP). (Underlying architecture of `Resemblyzer`).
6. McFee, B., et al. (2015). *librosa: Audio and Music Signal Analysis in Python*. Proceedings of the 14th Python in Science Conference.
7. Cortes, C., & Vapnik, V. (1995). *Support-vector networks*. Machine Learning, 20(3), 273–297. (`scikit-learn` `SVC`).
8. Streamlit Inc. *Streamlit Documentation — App Architecture, Caching, Dialogs, and Secrets Management*. `https://docs.streamlit.io/`.
9. Supabase Inc. *Supabase Documentation — PostgreSQL, PostgREST Python Client, and Row Level Security*. `https://supabase.com/docs`.

---

## Annexures

### Annexure A: Repository Directory Structure

```text
ai-attendance-project-app-main/
├── app.py                                      # Application entry point & query routing
├── requirements.txt                            # Python dependencies
├── README.md
└── src/
    ├── components/
    │   ├── dialog_add_photo.py                 # Camera & multi-file photo upload dialog
    │   ├── dialog_attendance_results.py        # Review & Confirm/Discard attendance dialog
    │   ├── dialog_auto_enroll.py               # Deep-link (?join-code=) enrollment dialog
    │   ├── dialog_create_subject.py            # Create new subject modal
    │   ├── dialog_enroll.py                    # Student manual join-code enrollment modal
    │   ├── dialog_enrolled_students.py         # Enrolled student roster & CSV export modal
    │   ├── dialog_share_subject.py             # QR code (segno) & join-link sharing modal
    │   ├── dialog_voice_attendance.py          # Classroom audio capture & voice scan modal
    │   ├── footer.py                           # Home & dashboard footers
    │   ├── header.py                           # Home & dashboard headers
    │   └── subject_card.py                     # Reusable subject card UI widget
    ├── database/
    │   ├── config.py                           # Supabase client initialization via st.secrets
    │   └── db.py                               # bcrypt auth & Supabase CRUD functions
    ├── pipelines/
    │   ├── face_pipeline.py                    # dlib 128-D embeddings, SVC training, prediction
    │   └── voice_pipeline.py                   # librosa VAD + Resemblyzer 256-D speaker ID
    ├── screens/
    │   ├── home_screen.py                      # Role selector (Teacher / Student portals)
    │   ├── student_screen.py                   # Face ID login, registration, student dashboard
    │   └── teacher_screen.py                   # Teacher auth, AI attendance, subjects, records
    └── ui/
        └── base_layout.py                      # Global typography, color palette, button CSS
```

### Annexure B: Supabase SQL Schema

```sql
CREATE TABLE public.teachers (
    teacher_id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    name TEXT NOT NULL
);

CREATE TABLE public.students (
    student_id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    name TEXT NOT NULL,
    face_embedding JSONB,
    voice_embedding JSONB
);

CREATE TABLE public.subjects (
    subject_id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    subject_code TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    section TEXT,
    teacher_id BIGINT NOT NULL REFERENCES public.teachers(teacher_id) ON DELETE CASCADE
);

CREATE TABLE public.subject_students (
    id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    student_id BIGINT NOT NULL REFERENCES public.students(student_id) ON DELETE CASCADE,
    subject_id BIGINT NOT NULL REFERENCES public.subjects(subject_id) ON DELETE CASCADE,
    enrolled_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE (student_id, subject_id)
);

CREATE TABLE public.attendance_logs (
    id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    student_id BIGINT NOT NULL REFERENCES public.students(student_id) ON DELETE CASCADE,
    subject_id BIGINT NOT NULL REFERENCES public.subjects(subject_id) ON DELETE CASCADE,
    timestamp TIMESTAMPTZ NOT NULL,
    is_present BOOLEAN NOT NULL
);
```

### Annexure C: Deployment & Execution Steps

1. **Create Virtual Environment & Install Packages:**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
2. **Configure Secrets (`.streamlit/secrets.toml`):**
   ```toml
   SUPABASE_URL = "https://<project-id>.supabase.co"
   SUPABASE_KEY = "<your-supabase-key>"
   APP_DOMAIN = "http://localhost:8501"
   ```
3. **Launch Application:**
   ```powershell
   streamlit run app.py
   ```
