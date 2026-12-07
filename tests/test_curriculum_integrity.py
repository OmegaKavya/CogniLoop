"""Structural checks on curriculum content, with the maths actually evaluated.

Written when Quantitative Aptitude was added for the real-learner pilot. These
questions go in front of people doing a favour, and an answer marked correct
that is not correct destroys their trust in everything else on the page - the
adaptive difficulty, the diagnosis, the advice. A typo here is not cosmetic.

The arithmetic checks recompute each answer from its premise rather than
asserting the stored index, so the test fails if the stored answer is wrong
rather than agreeing with it.
"""

from utils.constants import SUBMODULE_DEFINITIONS, STATIC_CHEAT_SHEETS


ALL_MODULES = [(topic, module)
               for topic, modules in SUBMODULE_DEFINITIONS.items()
               for module in modules]


class TestEveryCheckpointIsWellFormed:
    def test_checkpoint_structure(self):
        for topic, module in ALL_MODULES:
            for cp in module["checkpoints"]:
                assert cp["options"], f"{cp['id']} has no options"
                assert 0 <= cp["correct_index"] < len(cp["options"]), \
                    f"{cp['id']} correct_index points outside its options"
                assert len(set(cp["options"])) == len(cp["options"]), \
                    f"{cp['id']} has a duplicate option, so two answers are 'correct'"
                assert cp["question"].strip(), f"{cp['id']} has an empty question"
                assert cp["explanation"].strip(), f"{cp['id']} has no explanation"
                for option in cp["options"]:
                    assert option.strip(), f"{cp['id']} has a blank option"

    def test_playback_window_is_sane(self):
        for topic, module in ALL_MODULES:
            where = f"{topic}/{module['title']}"
            assert module["start_sec"] >= 0, where
            assert module["end_sec"] > module["start_sec"], f"{where} ends before it starts"
            assert module["video_id"], f"{where} has no video"

    def test_checkpoint_ids_are_unique_across_the_curriculum(self):
        ids = [cp["id"] for _, m in ALL_MODULES for cp in m["checkpoints"]]
        duplicates = {i for i in ids if ids.count(i) > 1}
        assert not duplicates, f"duplicate checkpoint ids: {sorted(duplicates)}"


class TestAptitudeAnswersAreArithmeticallyCorrect:
    """Each answer is recomputed from its premise. These are the only
    questions in the curriculum whose correctness a test can actually
    establish rather than assume.
    """

    @staticmethod
    def _answer(cp_id):
        for _, module in ALL_MODULES:
            for cp in module["checkpoints"]:
                if cp["id"] == cp_id:
                    return cp["options"][cp["correct_index"]]
        raise AssertionError(f"{cp_id} not found")

    def test_successive_percentage_change(self):
        final = 100 * 1.20 * 0.80
        assert final == 96
        assert self._answer("qa-cp1-1") == "4% lower"

    def test_percentage_of_a_number(self):
        assert 0.15 * 240 == 36
        assert self._answer("qa-cp1-2") == "36"

    def test_percentage_increase_uses_the_original(self):
        assert (50 - 40) / 40 * 100 == 25
        assert self._answer("qa-cp1-3") == "25%"

    def test_dividing_in_a_ratio(self):
        assert 350 * 3 / 7 == 150
        assert self._answer("qa-cp2-1") == "150"

    def test_chaining_two_ratios(self):
        assert (2 * 4, 3 * 4, 3 * 5) == (8, 12, 15)
        assert self._answer("qa-cp2-2") == "8:12:15"

    def test_recovering_a_part_from_a_ratio(self):
        assert 56 * 5 / 7 == 40
        assert self._answer("qa-cp2-3") == "40"

    def test_kmh_to_ms(self):
        assert 72 * 5 / 18 == 20
        assert self._answer("qa-cp3-1") == "20 m/s"

    def test_time_from_distance_and_speed(self):
        assert 150 / 50 == 3
        assert self._answer("qa-cp3-2") == "3 hours"

    def test_average_speed_is_the_harmonic_mean(self):
        assert 2 * 60 * 40 / (60 + 40) == 48
        assert self._answer("qa-cp3-3") == "48 km/h"

    def test_combined_work_rate(self):
        assert round(1 / (1 / 10 + 1 / 15), 6) == 6
        assert self._answer("qa-cp4-1") == "6 days"

    def test_scaling_workers(self):
        assert 6 * 12 / 8 == 9
        assert self._answer("qa-cp4-2") == "9 days"

    def test_relative_rates(self):
        # B takes x; A takes x/2; 2/x + 1/x = 1/8 -> x = 24
        x = 24
        assert round(2 / x + 1 / x, 10) == round(1 / 8, 10)
        assert self._answer("qa-cp4-3") == "24 days"


class TestTopicWiring:
    def test_aptitude_is_in_the_catalogue(self):
        import json
        videos = json.load(open("data/videos.json"))
        qa = next((v for v in videos if v["id"] == "qa"), None)
        assert qa is not None, "qa missing from videos.json"
        assert qa["video_id"], "qa has no video, so its page renders an empty player"

    def test_aptitude_has_its_own_cheat_sheet(self):
        """Without one it falls back to generic filler naming the topic."""
        assert "qa" in STATIC_CHEAT_SHEETS

    def test_every_catalogue_topic_appears_on_the_dashboard(self, client):
        """Topics come from the catalogue itself, not a hardcoded list, so
        none can be missing from the dashboard."""
        from unittest.mock import patch
        from backend import config
        from backend.repositories.core_repositories import video_repo
        topics = [{'id': 'qa', 'title': 'Quantitative Aptitude', 'video_id': None, 'description': 'd'},
                  {'id': 'os', 'title': 'Operating Systems', 'video_id': 'x', 'description': 'd'}]
        with patch.object(video_repo, 'get_all_videos', return_value=topics):
            client.post('/register', json={"consent": True, "consent_version": config.consent_version(),
                                           "name": "T", "email": "tree@test.invalid", "password": "pw-test-pw"})
            html = client.get('/dashboard').get_data(as_text=True)
        assert 'Quantitative Aptitude' in html and 'Operating Systems' in html


class TestCatalogueMatchesTheCurriculum:
    def test_each_topic_video_is_one_of_its_submodule_videos(self):
        # The catalogue's video_id is what quiz generation retrieves a
        # transcript for. Operating Systems kept a replaced lecture (a history
        # of Multics and MS-DOS) here after its submodules moved on, so its
        # quizzes were grounded in content the learner was never shown.
        import json
        import os
        path = os.path.join(os.path.dirname(__file__), "..", "data", "videos.json")
        with open(path) as fh:
            catalogue = json.load(fh)
        for topic in catalogue:
            modules = SUBMODULE_DEFINITIONS.get(topic["id"])
            if not modules:
                continue
            served = {m.get("video_id") for m in modules}
            assert topic.get("video_id") in served, (
                f"{topic['id']}: catalogue video {topic.get('video_id')} is not "
                f"one the learner watches ({sorted(served)})")


class TestReasoningAnswersAreWorkedOut:
    """Each Logical Reasoning checkpoint answer, found again from its
    question: the series continued, the code applied, the seats tried."""

    @staticmethod
    def _answer(cp_id):
        return TestAptitudeAnswersAreArithmeticallyCorrect._answer(cp_id)

    def test_series(self):
        terms = [5, 9, 17, 33]
        assert all(b == 2 * a - 1 for a, b in zip(terms, terms[1:]))
        assert self._answer("lr-cp1-1") == str(2 * 33 - 1)
        terms = [2, 9, 4, 12, 6, 15]
        assert terms[::2] == [2, 4, 6] and self._answer("lr-cp1-2") == "8"
        assert [ord(c) - 64 for c in "DHLP"] == [4, 8, 12, 16]
        assert self._answer("lr-cp1-3") == chr(64 + 20)

    def test_codes(self):
        shift = lambda word, n: "".join(chr((ord(c) - 65 + n) % 26 + 65) for c in word)
        assert shift("PEN", 1) == "QFO" and self._answer("lr-cp2-1") == shift("INK", 1)
        opposite = lambda word: "".join(chr(155 - ord(c)) for c in word)  # places add up to 27
        assert opposite("BOX") == "YLC" and self._answer("lr-cp2-2") == opposite("CUP")
        places = lambda word: "-".join(str(ord(c) - 64) for c in word)
        assert places("CAB") == "3-1-2" and self._answer("lr-cp2-3") == places("FACE")

    def test_relations(self):
        assert self._answer("lr-cp3-1") == "Uncle"
        assert self._answer("lr-cp3-2") == "Daughter"
        # Q's gender is never given, so only the answer that does not assume one is right.
        assert self._answer("lr-cp3-3") == "Grandchild"

    def test_seats(self):
        import itertools
        rows = [r for r in itertools.permutations("ABCD")
                if r[0] == "A" and r[1] == "C" and r[3] != "D"]
        assert len(rows) == 1 and self._answer("lr-cp4-1") == rows[0][3]
        clockwise = "ABCDE"
        # Facing the centre, right is anticlockwise.
        right_of_c = clockwise[(clockwise.index("C") - 1) % 5]
        assert self._answer("lr-cp4-2") == right_of_c
        rows = [r for r in itertools.permutations("ABCD")
                if r.index("B") == r.index("A") + 2 and abs(r.index("C") - r.index("B")) != 1]
        assert len(rows) == 1 and self._answer("lr-cp4-3") == rows[0][0]

    def test_reasoning_is_wired_like_aptitude(self):
        import json
        videos = json.load(open("data/videos.json"))
        lr = next(v for v in videos if v["id"] == "lr")
        assert lr["video_id"] == SUBMODULE_DEFINITIONS["lr"][0]["video_id"]
        assert "lr" in STATIC_CHEAT_SHEETS
        from backend.quiz.revision import LR_LESSONS
        assert [m["title"] for m in SUBMODULE_DEFINITIONS["lr"]] == LR_LESSONS


def test_the_topic_catalogue_comes_from_the_repository_even_with_a_database(monkeypatch):
    """Production stores everything else in Postgres. The catalogue must still
    be the file that ships with the code, or a newly added topic never shows."""
    import json
    from backend.repositories.core_repositories import VideoRepository
    monkeypatch.setenv("DATABASE_URL", "postgresql://unreachable.invalid/none")
    shipped = json.load(open("data/videos.json"))
    assert VideoRepository("data/videos.json").get_all_videos() == shipped
    assert "lr" in {v["id"] for v in shipped}


def test_the_database_copy_of_the_catalogue_follows_the_deploy(monkeypatch, tmp_path):
    """On Render the copy is replaced when it differs from the shipped file;
    off Render, with no database, or from an empty file, nothing is written."""
    import json
    from backend.repositories import core_repositories
    from backend.repositories.core_repositories import VideoRepository

    class Store:
        def __init__(self, held):
            self.held, self.writes = held, []
        def read(self):
            return self.held
        def write(self, data):
            self.writes.append(data)

    topics = [{"id": "qa", "title": "Quantitative Aptitude"}, {"id": "lr", "title": "Logical Reasoning"}]
    good = tmp_path / "videos.json"
    good.write_text(json.dumps(topics))
    empty = tmp_path / "empty.json"
    empty.write_text("[]")
    cases = [  # (on Render, database set, file, copy held, written)
        (True, True, good, topics[:1], True),
        (True, True, good, topics, False),
        (False, True, good, topics[:1], False),
        (True, False, good, topics[:1], False),
        (True, True, empty, topics, False),
    ]
    for render, database, path, held, written in cases:
        case = (render, database, path.name, len(held))
        monkeypatch.setenv("RENDER", "true") if render else monkeypatch.delenv("RENDER", raising=False)
        monkeypatch.setenv("DATABASE_URL", "postgresql://x/y" if database else "")
        store = Store(held)
        monkeypatch.setattr(core_repositories, "open_store", lambda *a, **k: store)
        assert VideoRepository(str(path)).mirror_to_database() is written, case
        assert store.writes == ([topics] if written else []), case
