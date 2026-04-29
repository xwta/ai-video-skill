CONTENT_TEMPLATE_MAP={"product_demo":"douyin_product","talking_head":"talking_head_fast","tutorial":"tutorial_step","vlog":"vlog_warm","dance":"dance_beat","screen_recording":"tutorial_step","before_after":"product_before_after","mixed_clip":"batch_default"}
def select_template_for_content(content_type: str, platform: str="douyin", target_duration: int=30, user_template: str|None=None)->str:
    if user_template and user_template!="auto": return user_template
    return CONTENT_TEMPLATE_MAP.get(content_type,"batch_default")
