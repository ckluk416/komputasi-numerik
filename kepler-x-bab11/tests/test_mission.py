from unittest.mock import patch

from mission import BACKUP, DURATION, NOISE, PRIMARY, Mission, calibration_passes


def test_five_minute_route_and_expected_backup_scans():
    mission = Mission(32, NOISE[0][1], 42)
    mission.advance(DURATION - 1)
    assert not mission.finished
    mission.advance(1)
    assert mission.finished and len(mission.scans) == 7
    assert [s.sector for s in mission.scans if s.backup] == [1, 3]
    assert all(s.success for s in mission.sector_scans.values())


def test_gate_uses_first_scan_when_frequency_matches():
    mission = Mission(128, NOISE[0][1], 42)
    mission.advance(DURATION)
    assert len(mission.scans) == 5
    assert all(s.success and s.detected == s.reference for s in mission.scans)


def test_pause_and_backup_failure():
    mission = Mission(64, NOISE[0][1], 42)
    mission.paused = True
    mission.advance(60)
    assert mission.elapsed == 0 and not mission.scans
    mission.paused = False
    with patch("solvers.spectrum.dominant_frequency", return_value=1.0):
        mission.advance(PRIMARY)
        assert len(mission.scans) == 1
        mission.advance(BACKUP - PRIMARY)
        assert len(mission.scans) == 2 and mission.scans[-1].backup
        assert not mission.sector_scans[0].success



def test_calibration_rejects_late_aliasing_before_start():
    assert not calibration_passes(64)
    assert not calibration_passes(96)
    assert not calibration_passes(104)
    assert calibration_passes(128)
