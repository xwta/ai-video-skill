from auto_video_skill.subject_tracker import TrackingBox, TrackingTrack
from auto_video_skill.smart_crop import build_smart_crop_keyframes
def test_smart_crop():
    assert build_smart_crop_keyframes(TrackingTrack('subject', [TrackingBox(0,500,200,200,400,0.8)]),1920,1080)[0]['w'] > 0
