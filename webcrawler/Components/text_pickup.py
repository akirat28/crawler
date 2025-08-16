import re

def pickup(text_arr, start, end):
    # 配列を連結してからstart/endで抜き出す方式
    joined = "".join(text_arr)
    if start:
        s = joined.find(start)
        if s == -1:
            return [""]
        s_idx = s + len(start)
    else:
        s_idx = 0
    if end:
        e_idx = joined.find(end, s_idx)
        if e_idx == -1:
            e_idx = len(joined)
    else:
        e_idx = len(joined)
    return [joined[s_idx:e_idx]]

    