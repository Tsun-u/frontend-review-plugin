from pathlib import Path

import pytest

import numpy as np

from app.workers.deepgaze_worker import _centerbias_for, _predict_saliency, run_deepgaze

FIXTURE = Path(__file__).parent / "fixtures" / "sample_screenshot.png"


def test_centerbias_is_normalized_log_density_peaking_near_center():
    centerbias = _centerbias_for(576, 1024)
    assert centerbias.shape == (576, 1024)
    assert np.isclose(np.exp(centerbias).sum(), 1.0)
    peak_y, peak_x = np.unravel_index(np.argmax(centerbias), centerbias.shape)
    assert abs(peak_y - 288) < 576 * 0.25
    assert abs(peak_x - 512) < 1024 * 0.25


@pytest.mark.slow
def test_saliency_keeps_screenshot_size_after_downscaled_inference():
    img_arr = np.full((1080, 1920, 3), 250, dtype=np.uint8)
    saliency = _predict_saliency(img_arr)
    assert saliency.shape == (1080, 1920)
    assert np.isclose(saliency.sum(), 1.0, atol=1e-4)


@pytest.mark.slow
async def test_deepgaze_produces_heatmap():
    screenshot_bytes = FIXTURE.read_bytes()
    result = await run_deepgaze(
        screenshot_bytes=screenshot_bytes,
        review_id="test-dg-01",
        viewport="desktop",
    )
    assert result.saliency_heatmap.startswith("asset://")
    assert result.saliency_overlay.startswith("asset://")
    assert len(result.top_fixation_points) == 10
    for p in result.top_fixation_points:
        assert p.weight > 0
    assert result.ctas_detected == []
