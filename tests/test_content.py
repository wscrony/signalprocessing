"""Every quiz answer is recomputed here independently of the text that states it."""

import numpy as np
import pytest

from lectures.lec01 import common as cm
from lectures.lec01 import (
    s1_signal,
    s2_processing,
    s3_noise,
    s4_distortion,
    s5_extraction,
    s6_models,
    s7_math,
    s9_quiz,
)
from sp import dsp, quiz, signals

SECTION_QUESTIONS = [
    s1_signal.Q_SAMPLES,
    s1_signal.Q_DIMS,
    s2_processing.Q_MA,
    s2_processing.Q_PURPOSE,
    s3_noise.Q_STD,
    s3_noise.Q_WHY,
    s4_distortion.Q_ECHO,
    s4_distortion.Q_INVERSE,
    s5_extraction.Q_RANGE,
    s5_extraction.Q_PEAK,
    s6_models.Q_COMPLEX,
    s6_models.Q_WHICH,
    s7_math.Q_INNER,
    s7_math.Q_ORTHO,
]
ALL = SECTION_QUESTIONS + list(s9_quiz.QUESTIONS)
BY_ID = {q.qid: q for q in ALL}


def test_question_ids_are_unique():
    assert len(BY_ID) == len(ALL)


@pytest.mark.parametrize("q", ALL, ids=lambda q: q.qid)
def test_questions_are_well_formed(q):
    assert q.prompt and q.explain and q.level in ("중", "상")
    if isinstance(q, quiz.Choice):
        assert 0 <= q.answer < len(q.options) and len(set(q.options)) == len(q.options)
        assert quiz.is_correct(q, q.answer)
        assert not quiz.is_correct(q, (q.answer + 1) % len(q.options))
    else:
        assert quiz.is_correct(q, q.answer)
        assert not quiz.is_correct(q, q.answer + 3 * q.tol + 1e-9)
        assert not quiz.is_correct(q, None)


def _num(qid):
    return BY_ID[qid].answer


def test_numeric_answers_match_independent_computation():
    assert _num("l1_sig_samples") == 360 * 10
    assert _num("l1_proc_ma") == pytest.approx(dsp.causal_moving_average([3, 0, 6, 9], 3)[3])
    assert _num("l1_noise_std") == pytest.approx(0.2 / np.sqrt(16))
    assert _num("l1_dist_echo") == pytest.approx(dsp.remove_echo([2, 4, 1, 0], 0.5, 2)[3])
    assert _num("l1_ext_range") == pytest.approx(dsp.range_from_delay(0.8e-3) / 1000)
    assert _num("l1_math_inner") == dsp.inner([1, 2, 2], [2, 1, 2])

    assert _num("l1_q02") == 8000 * 2.5
    assert _num("l1_q03") == 100 * 100 * 20 * 5
    assert _num("l1_q04") == pytest.approx(dsp.moving_average([4, 1, 4, 3, 0], 3)[2])
    assert _num("l1_q05") == pytest.approx(0.3 / np.sqrt(9))
    assert 1 / np.sqrt(_num("l1_q06")) == pytest.approx(1 / 5)
    assert _num("l1_q08") == pytest.approx(dsp.remove_echo([4, 4, 3], 0.5, 1)[2])
    assert _num("l1_q10") == pytest.approx(dsp.range_from_delay(250e-6) / 1000)
    assert _num("l1_q11") == pytest.approx(dsp.velocity_from_doppler(-4e3, 10e9))
    assert _num("l1_q14") == dsp.inner([2, -1, 3], [1, 4, 2])
    assert _num("l1_q15") == pytest.approx(dsp.cos_angle([3, 4], [4, 3]))


def test_choice_answers_that_can_be_computed():
    # sinusoids with different cycle counts are orthogonal -> option "0"
    n = np.arange(64)
    ip = dsp.inner(np.cos(2 * np.pi * 3 * n / 64), np.cos(2 * np.pi * 5 * n / 64))
    q = BY_ID["l1_math_ortho"]
    assert abs(ip) < 1e-9 and q.options[q.answer] == "0"

    # a larger noise level moves the best window length up (l1_q07)
    _, s, _ = signals.ecg()
    best = [cm.MA_SIZES[np.argmin(dsp.ma_tradeoff(s, sg, cm.MA_SIZES, cm.ECG_MARGIN)[2])] for sg in (0.12, 0.30, 0.36)]
    assert best[0] == 7 and best[1] == 13 and best[2] >= best[1]
    assert BY_ID["l1_q07"].answer == 0

    # 100 times more measurements -> 10 times smaller standard deviation (l1_q16)
    q = BY_ID["l1_q16"]
    assert np.sqrt(100) == 10 and q.options[q.answer].startswith("10분의 1")

    # a pulse twice as long: peak x2, noise spread x sqrt(2) (l1_q12)
    rng = np.random.default_rng(0)
    p1, p2 = np.ones(100), np.ones(200)
    assert p2 @ p2 == 2 * (p1 @ p1)
    noise = rng.standard_normal((20000, 200))
    ratio = (noise @ p2).std() / (noise[:, :100] @ p1).std()
    assert ratio == pytest.approx(np.sqrt(2), rel=0.03) and BY_ID["l1_q12"].answer == 1


def test_numbers_quoted_in_the_text():
    # sample counting example (section Signal)
    assert 44_100 * 180 * 2 == 15_876_000
    assert 1920 * 1080 * 3 * 30 * 10 == 1_866_240_000
    # radar worked example (section 3)
    assert dsp.range_from_delay(400e-6) == pytest.approx(60_000)
    assert dsp.velocity_from_doppler(8e3, 10e9) == pytest.approx(120)
    assert 2 * 150 / dsp.C_LIGHT == pytest.approx(1e-6)
    assert dsp.doppler_from_velocity(1.5, 10e9) == pytest.approx(100)
    assert dsp.range_from_delay(1e-6) == pytest.approx(150)
    # averaging example (section math)
    assert (6 / 1) ** 2 == 36 and (6 / 0.5) ** 2 == 144
    # SNR table
    assert 10 * np.log10(100) == pytest.approx(20)
    # the simulated radar pulse lasts long enough for the stated range span
    assert dsp.range_from_delay((cm.RADAR_N / cm.RADAR_FS) - cm.PULSE_WIDTH) >= 100_000
