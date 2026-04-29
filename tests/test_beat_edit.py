from auto_video_skill.beat_detect import BeatInfo
from auto_video_skill.beat_edit import align_cuts_to_beats
def test_align():
    assert align_cuts_to_beats([{'source_start':1.05,'source_end':2.1,'keep':True}], BeatInfo(120,[1.0,2.0],[],[],.8), .1)[0]['target_start'] == 1.0
