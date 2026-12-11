"""Automated verification tests for SnapClass pipelines, threshold config, and Streamlit UI."""

from __future__ import annotations

import inspect
import os
import sys
from pathlib import Path
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# Ensure config.py can initialize Supabase client cleanly during offline tests
os.environ.setdefault("SUPABASE_URL", "https://example.supabase.co")
os.environ.setdefault("SUPABASE_KEY", "test-anon-key")


class TestRecognitionConfigAndPipelines(unittest.TestCase):
    def test_dotenv_parser(self):
        import tempfile
        from src.database.config import _load_dotenv_file

        with tempfile.TemporaryDirectory() as tmpdir:
            env_file = Path(tmpdir) / ".env"
            env_file.write_text(
                '# comment\nSUPABASE_URL="https://demo.supabase.co"\nSUPABASE_KEY=abc123\n',
                encoding="utf-8",
            )
            parsed = _load_dotenv_file(env_file)
            self.assertEqual(parsed["SUPABASE_URL"], "https://demo.supabase.co")
            self.assertEqual(parsed["SUPABASE_KEY"], "abc123")

    def test_centralized_threshold_is_0_8(self):
        from src.config import FACE_RECOGNITION_THRESHOLD, VOICE_RECOGNITION_THRESHOLD
        from src.pipelines.face_pipeline import predict_attendance, recognize_faces

        self.assertEqual(FACE_RECOGNITION_THRESHOLD, 0.8)
        self.assertEqual(VOICE_RECOGNITION_THRESHOLD, 0.65)
        sig_pred = inspect.signature(predict_attendance)
        sig_rec = inspect.signature(recognize_faces)
        self.assertEqual(sig_pred.parameters["resemblance_threshold"].default, 0.8)
        self.assertEqual(sig_rec.parameters["resemblance_threshold"].default, 0.8)

    def test_preprocess_rgb_image_guards(self):
        from src.pipelines.face_pipeline import preprocess_rgb_image

        arr, err = preprocess_rgb_image(None)
        self.assertIsNone(arr)
        self.assertIsNotNone(err)

        tiny = np.zeros((40, 40, 3), dtype=np.uint8)
        arr, err = preprocess_rgb_image(tiny)
        self.assertIsNone(arr)
        self.assertIn("too small", err)

        blank = np.full((120, 120, 3), 128, dtype=np.uint8)
        arr, err = preprocess_rgb_image(blank)
        self.assertIsNone(arr)
        self.assertIn("blank", err)

        rgba = np.random.default_rng(1).integers(0, 255, size=(120, 120, 4), dtype=np.uint8)
        arr, err = preprocess_rgb_image(rgba)
        self.assertIsNone(err)
        self.assertEqual(arr.shape, (120, 120, 3))
        self.assertEqual(arr.dtype, np.uint8)

    def test_euclidean_matching_at_0_8_and_deduplication(self):
        from src.pipelines.face_pipeline import draw_annotated_faces, predict_attendance, recognize_faces

        rng = np.random.default_rng(7)
        valid_img = rng.integers(0, 255, size=(160, 160, 3), dtype=np.uint8)

        base_vec = np.zeros(128, dtype=np.float64)
        # Distance = sqrt(128 * delta^2); for delta = 0.064, L2 = 0.724 (between 0.55 and 0.80)
        genuine_probe = np.full(128, 0.064, dtype=np.float64)
        # Impostor probe at L2 = 0.95 (> 0.80)
        impostor_probe = np.full(128, 0.95 / np.sqrt(128), dtype=np.float64)

        students = [
            {"student_id": 101, "name": "Alice", "face_embedding": base_vec.tolist()},
            {"student_id": 102, "name": "Bob", "face_embedding": np.full(128, 1.0).tolist()},
        ]

        with patch("src.pipelines.face_pipeline.get_all_students", return_value=students), patch(
            "src.pipelines.face_pipeline.get_face_embeddings_with_boxes",
            return_value=(
                [genuine_probe, genuine_probe + 0.005, impostor_probe],
                [(10, 80, 80, 10), (10, 150, 80, 90), (85, 80, 155, 10)],
                None,
            ),
        ):
            rec = recognize_faces(valid_img, allowed_student_ids=[101, 102])
            self.assertEqual(rec["status"], "ok")
            self.assertEqual(rec["num_faces"], 3)
            self.assertEqual(list(rec["matches"].keys()), [101])
            self.assertEqual(rec["unmatched_faces"], 2)

            rec_filtered = recognize_faces(valid_img, allowed_student_ids=[102])
            self.assertEqual(rec_filtered["matches"], {})

            detected, all_ids, n_faces = predict_attendance(valid_img)
            self.assertEqual(detected, {101: True})
            self.assertEqual(all_ids, [101, 102])
            self.assertEqual(n_faces, 3)

            annotated = draw_annotated_faces(valid_img, rec["face_annotations"])
            self.assertIsInstance(annotated, Image.Image)

    def test_no_faces_and_no_embeddings_handling(self):
        from src.pipelines.face_pipeline import recognize_faces

        valid_img = np.random.default_rng(2).integers(0, 255, size=(120, 120, 3), dtype=np.uint8)

        with patch("src.pipelines.face_pipeline.get_face_embeddings_with_boxes", return_value=([], [], None)):
            rec = recognize_faces(valid_img)
            self.assertEqual(rec["status"], "no_faces_detected")
            self.assertEqual(rec["num_faces"], 0)

        with patch("src.pipelines.face_pipeline.get_all_students", return_value=[]), patch(
            "src.pipelines.face_pipeline.get_face_embeddings_with_boxes",
            return_value=([np.zeros(128)], [(10, 60, 60, 10)], None),
        ):
            rec = recognize_faces(valid_img)
            self.assertEqual(rec["status"], "no_enrolled_embeddings")
            self.assertEqual(rec["num_faces"], 1)

    def test_voice_identify_speaker_normalization(self):
        from src.pipelines.voice_pipeline import identify_speaker

        v = np.ones(256, dtype=np.float64) * 2.0
        candidates = {1: (np.ones(256, dtype=np.float64) * 5.0).tolist()}
        sid, score = identify_speaker(v, candidates)
        self.assertEqual(sid, 1)
        self.assertAlmostEqual(score, 1.0, places=5)

    def test_deduplicate_attendance_logs(self):
        from src.components.dialog_attendance_results import _deduplicate_logs

        logs = [
            {"student_id": 1, "subject_id": 10, "timestamp": "t", "is_present": False},
            {"student_id": 1, "subject_id": 10, "timestamp": "t", "is_present": True},
            {"student_id": 2, "subject_id": 10, "timestamp": "t", "is_present": False},
        ]
        deduped = _deduplicate_logs(logs)
        self.assertEqual(len(deduped), 2)
        by_id = {d["student_id"]: d for d in deduped}
        self.assertTrue(by_id[1]["is_present"])
        self.assertFalse(by_id[2]["is_present"])

    def test_validation_sweep(self):
        from src.pipelines.validation import _generate_benchmark_dataset, sweep_thresholds

        embs, lbls = _generate_benchmark_dataset(num_identities=4, samples_per_identity=3)
        metrics = sweep_thresholds(embs, lbls)
        self.assertTrue(any(m.threshold == 0.8 for m in metrics))
        for m in metrics:
            self.assertGreaterEqual(m.accuracy, 0.0)
            self.assertLessEqual(m.accuracy, 1.0)


class TestTeacherAuthHelpers(unittest.TestCase):
    def test_register_teacher_validation_and_creation(self):
        from src.screens.teacher_screen import register_teacher

        ok, msg = register_teacher("", "Dr. Roy", "pass", "pass")
        self.assertFalse(ok)
        self.assertIn("required", msg)

        with patch("src.screens.teacher_screen.check_teacher_exists", return_value=True):
            ok, msg = register_teacher("roy", "Dr. Roy", "pass", "pass")
            self.assertFalse(ok)
            self.assertIn("taken", msg)

        with patch("src.screens.teacher_screen.check_teacher_exists", return_value=False):
            ok, msg = register_teacher("roy", "Dr. Roy", "pass1", "pass2")
            self.assertFalse(ok)
            self.assertIn("match", msg)

        with patch("src.screens.teacher_screen.check_teacher_exists", return_value=False), patch(
            "src.screens.teacher_screen.create_teacher", return_value=[{"teacher_id": 1}]
        ) as mock_create:
            ok, msg = register_teacher("roy", "Dr. Roy", "secret123", "secret123")
            self.assertTrue(ok)
            mock_create.assert_called_once_with("roy", "secret123", "Dr. Roy")


class TestStreamlitAppNavigation(unittest.TestCase):
    def test_missing_secrets_shows_setup_screen_without_crashing(self):
        from streamlit.testing.v1 import AppTest

        with patch("src.database.config._get_config_value", return_value=None):
            at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=15)
            at.run()
            self.assertFalse(at.exception)
            self.assertTrue(any("Supabase Configuration Required" in s.value for s in at.subheader))

    def test_home_teacher_and_student_screens_and_workflows(self):
        from streamlit.testing.v1 import AppTest

        fake_subjects = [
            {
                "subject_id": 1,
                "subject_code": "CS101",
                "name": "Machine Learning",
                "section": "A",
                "teacher_id": 1,
                "total_students": 2,
                "total_classes": 1,
            },
            {
                "subject_id": 2,
                "subject_code": "CS202",
                "name": "Deep Learning",
                "section": "B",
                "teacher_id": 1,
                "total_students": 1,
                "total_classes": 1,
            },
        ]
        fake_records = [
            {
                "student_id": 10,
                "subject_id": 1,
                "timestamp": "2026-12-10T09:30:00",
                "is_present": True,
                "subjects": {"name": "Machine Learning", "subject_code": "CS101"},
            },
            {
                "student_id": 11,
                "subject_id": 1,
                "timestamp": "2026-12-10T09:30:00",
                "is_present": False,
                "subjects": {"name": "Machine Learning", "subject_code": "CS101"},
            },
        ]
        fake_enrolled = [
            {"students": {"student_id": 10, "name": "Hamza Rizvi", "face_embedding": [0.1] * 128, "voice_embedding": [0.1] * 256}},
            {"students": {"student_id": 11, "name": "Aarav Sharma", "face_embedding": [0.2] * 128, "voice_embedding": None}},
        ]
        fake_student_subjects = [
            {
                "subject_id": 1,
                "student_id": 10,
                "subjects": {
                    "subject_id": 1,
                    "subject_code": "CS101",
                    "name": "Machine Learning",
                    "section": "A",
                },
            }
        ]
        sample_photo = Image.fromarray(
            np.random.default_rng(4).integers(0, 255, size=(120, 120, 3), dtype=np.uint8)
        )
        fake_recognition = {
            "status": "ok",
            "message": "Detected 1 face(s); matched 1 student(s).",
            "matches": {10: {"distance": 0.62, "box": (10, 80, 80, 10), "name": "Hamza Rizvi"}},
            "all_student_ids": [10, 11],
            "num_faces": 1,
            "unmatched_faces": 0,
            "face_annotations": [
                {"box": (10, 80, 80, 10), "matched": True, "student_id": 10, "name": "Hamza Rizvi", "distance": 0.62}
            ],
        }

        with patch("src.screens.teacher_screen.get_teacher_subjects", return_value=fake_subjects), patch(
            "src.screens.teacher_screen.get_attendance_for_teacher", return_value=fake_records
        ), patch(
            "src.screens.teacher_screen.get_subject_students", return_value=fake_enrolled
        ), patch(
            "src.screens.teacher_screen.recognize_faces", return_value=fake_recognition
        ), patch(
            "src.screens.student_screen.get_student_subjects", return_value=fake_student_subjects
        ), patch(
            "src.screens.student_screen.get_student_attendance", return_value=fake_records[:1]
        ):
            at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=15)
            at.run()
            self.assertFalse(at.exception)
            self.assertTrue(any("Smart Attendance. Powered by AI." in m.value for m in at.markdown))

            # Navigate to Teacher Portal & Register screen
            at.button[0].click().run()
            self.assertFalse(at.exception)
            self.assertEqual(at.session_state["login_type"], "teacher")
            self.assertTrue(any("Teacher Sign In" in h.value for h in at.header))
            at.button[2].click().run()
            self.assertFalse(at.exception)
            self.assertTrue(any("Create Teacher Account" in h.value for h in at.header))

            # Simulate logged-in teacher & test all 4 tabs
            at.session_state["teacher_data"] = {"teacher_id": 1, "name": "Dr. Ananya Roy", "username": "ananyaroy"}
            at.run()
            self.assertFalse(at.exception)

            # Take Attendance: queue two photos, remove one, run Face AI Analysis
            at.button(key="nav_take_attendance").click().run()
            self.assertFalse(at.exception)
            at.session_state["attendance_images"] = [sample_photo, sample_photo]
            at.run()
            self.assertFalse(at.exception)
            at.button(key="remove_photo_0").click().run()
            self.assertFalse(at.exception)
            self.assertEqual(len(at.session_state["attendance_images"]), 1)

            # Run Face AI Analysis button
            run_btn = next(b for b in at.button if "Run Face AI Analysis" in b.label)
            run_btn.click().run()
            self.assertFalse(at.exception)

            # Manage Subjects & Attendance Records (with search filter + CSV)
            at.button(key="nav_manage_subjects").click().run()
            self.assertFalse(at.exception)

            at.button(key="nav_attendance_records").click().run()
            self.assertFalse(at.exception)
            at.text_input[0].input("CS101").run()
            self.assertFalse(at.exception)

            # Logout -> Back to Home -> Student Portal -> Dashboard
            at.button(key="loginbackbtn").click().run()
            self.assertFalse(at.exception)
            at.button(key="loginbackbtn").click().run()
            self.assertFalse(at.exception)
            at.button[1].click().run()
            self.assertFalse(at.exception)
            self.assertTrue(any("Sign In with Face ID" in h.value for h in at.header))

            at.session_state["student_data"] = {"student_id": 10, "name": "Hamza Rizvi"}
            at.run()
            self.assertFalse(at.exception)
            self.assertTrue(any("Your Enrolled Subjects" in s.value for s in at.subheader))


if __name__ == "__main__":
    unittest.main(verbosity=2)
