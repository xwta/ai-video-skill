from auto_video_skill.content_classifier import classify_video_content
def test_product_classifier():
    assert classify_video_content('这个产品价格优惠，下单很好用').content_type == 'product_demo'
