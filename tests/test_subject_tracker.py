from auto_video_skill.subject_tracker import TrackingBox, TrackingTrack
def test_tracking_model():
    assert TrackingTrack('subject', [TrackingBox(0,0,0,1,1,0.5)]).boxes[0].confidence == 0.5
