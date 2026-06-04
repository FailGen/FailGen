import copy
import json
import random
import re

EMPTY_MESSAGE = "转换操作成空值"


def is_empty_result(value):
    """判断结果是否为空"""
    return value is None or value == [] or value == ""


def safe_deepcopy(value):
    """安全深拷贝"""
    try:
        return copy.deepcopy(value)
    except Exception:
        return value


def mutate_output(output, max_attempts=10):
    """
    通用增强版突变函数，支持：
    - list3
    - dict
    - str
    - int / float
    - JSON字符串
    - 嵌套结构

    优先返回：
    1. 非空
    2. 与原值不同
    否则返回 EMPTY_MESSAGE
    """
    parsed, parsed_from_json = try_parse_json_string(output)

    for _ in range(max_attempts):
        candidate = safe_deepcopy(parsed)
        result = mutate_any(candidate)

        if is_empty_result(result):
            continue

        if result == parsed:
            continue

        if parsed_from_json:
            try:
                return json.dumps(result, ensure_ascii=False)
            except Exception:
                return str(result)

        return result

    return EMPTY_MESSAGE


def try_parse_json_string(value):
    """如果是 JSON 字符串就解析，否则原样返回"""
    if not isinstance(value, str):
        return value, False

    text = value.strip()
    if not text:
        return value, False

    if text[0] not in ['[', '{', '"'] and not text[0].isdigit() and text[0] not in ['-', 'n', 't', 'f']:
        return value, False

    try:
        return json.loads(text), True
    except Exception:
        return value, False


def mutate_any(value):
    """根据类型执行不同突变"""
    if isinstance(value, list):
        return mutate_list(value)
    elif isinstance(value, dict):
        return mutate_dict(value)
    elif isinstance(value, str):
        return mutate_string(value)
    elif isinstance(value, (int, float)):
        return mutate_number(value)
    else:
        return value


# =========================================================
# list 相关
# =========================================================

def mutate_list(lst):
    if not isinstance(lst, list):
        return lst

    operations = [
        swap_elements,
        add_random_element,
        remove_random_element,
        duplicate_element,
        reverse_list,
        shuffle_elements,
        replace_element,
        rotate_list,
        insert_at_random,
        change_value,
        increment_number_in_list,
        decrement_number_in_list,
        add_random_value_in_list,
        subtract_random_value_in_list,
        multiply_number_in_list,
        negate_number_in_list,
        mutate_nested_element,
        flatten_one_level_if_possible,
    ]

    random.shuffle(operations)
    original = safe_deepcopy(lst)

    for op in operations:
        try:
            candidate = safe_deepcopy(lst)
            result = op(candidate)
            if not is_empty_result(result) and result != original:
                return result
        except Exception:
            continue

    return lst


def swap_elements(lst):
    if len(lst) < 2:
        return lst
    i, j = random.sample(range(len(lst)), 2)
    lst[i], lst[j] = lst[j], lst[i]
    return lst


def add_random_element(lst):
    if len(lst) == 0:
        return lst
    element = safe_deepcopy(random.choice(lst))
    pos = random.randint(0, len(lst))
    lst.insert(pos, element)
    return lst


def remove_random_element(lst):
    if len(lst) <= 1:
        return lst
    idx = random.randint(0, len(lst) - 1)
    lst.pop(idx)
    return lst


def duplicate_element(lst):
    if len(lst) == 0:
        return lst
    idx = random.randint(0, len(lst) - 1)
    lst.insert(idx + 1, safe_deepcopy(lst[idx]))
    return lst


def reverse_list(lst):
    return lst[::-1]


def shuffle_elements(lst):
    random.shuffle(lst)
    return lst


def replace_element(lst):
    if len(lst) < 2:
        return lst
    idx = random.randint(0, len(lst) - 1)
    replacement_idx = random.choice([i for i in range(len(lst)) if i != idx])
    lst[idx] = safe_deepcopy(lst[replacement_idx])
    return lst


def rotate_list(lst):
    if len(lst) <= 1:
        return lst
    steps = random.randint(1, len(lst) - 1)
    return lst[steps:] + lst[:steps]


def insert_at_random(lst):
    if len(lst) == 0:
        return lst
    element = safe_deepcopy(random.choice(lst))
    pos = random.randint(0, len(lst))
    lst.insert(pos, element)
    return lst


def change_value(lst):
    if len(lst) == 0:
        return lst
    idx = random.randint(0, len(lst) - 1)
    lst[idx] = mutate_any(lst[idx])
    return lst


def increment_number_in_list(lst):
    indices = [i for i, x in enumerate(lst) if isinstance(x, (int, float))]
    if not indices:
        return lst
    idx = random.choice(indices)
    lst[idx] += 1
    return lst


def decrement_number_in_list(lst):
    indices = [i for i, x in enumerate(lst) if isinstance(x, (int, float))]
    if not indices:
        return lst
    idx = random.choice(indices)
    lst[idx] -= 1
    return lst


def add_random_value_in_list(lst):
    indices = [i for i, x in enumerate(lst) if isinstance(x, (int, float))]
    if not indices:
        return lst
    idx = random.choice(indices)
    lst[idx] += random.randint(1, 10)
    return lst


def subtract_random_value_in_list(lst):
    indices = [i for i, x in enumerate(lst) if isinstance(x, (int, float))]
    if not indices:
        return lst
    idx = random.choice(indices)
    lst[idx] -= random.randint(1, 10)
    return lst


def multiply_number_in_list(lst):
    indices = [i for i, x in enumerate(lst) if isinstance(x, (int, float))]
    if not indices:
        return lst
    idx = random.choice(indices)
    multiplier = random.choice([2, 3, 0.5, -1])
    result = lst[idx] * multiplier
    if isinstance(lst[idx], int) and isinstance(result, float) and result.is_integer():
        lst[idx] = int(result)
    else:
        lst[idx] = result
    return lst


def negate_number_in_list(lst):
    indices = [i for i, x in enumerate(lst) if isinstance(x, (int, float))]
    if not indices:
        return lst
    idx = random.choice(indices)
    lst[idx] = -lst[idx]
    return lst


def mutate_nested_element(lst):
    if len(lst) == 0:
        return lst
    idx = random.randint(0, len(lst) - 1)
    lst[idx] = mutate_any(lst[idx])
    return lst


def flatten_one_level_if_possible(lst):
    nested_indices = [i for i, x in enumerate(lst) if isinstance(x, list)]
    if not nested_indices:
        return lst
    idx = random.choice(nested_indices)
    sub = lst[idx]
    return lst[:idx] + sub + lst[idx + 1:]


# =========================================================
# dict 相关
# =========================================================

def mutate_dict(d):
    if not isinstance(d, dict):
        return d

    operations = [
        mutate_dict_value,
        remove_random_key,
        duplicate_random_key_as_new_key,
        add_similar_key_value,
    ]

    random.shuffle(operations)
    original = safe_deepcopy(d)

    for op in operations:
        try:
            candidate = safe_deepcopy(d)
            result = op(candidate)
            if not is_empty_result(result) and result != original:
                return result
        except Exception:
            continue

    return d


def mutate_dict_value(d):
    if not d:
        return d
    key = random.choice(list(d.keys()))
    d[key] = mutate_any(d[key])
    return d


def remove_random_key(d):
    if len(d) <= 1:
        return d
    key = random.choice(list(d.keys()))
    del d[key]
    return d


def duplicate_random_key_as_new_key(d):
    if not d:
        return d
    key = random.choice(list(d.keys()))
    new_key = f"{key}_copy"
    count = 1
    while new_key in d:
        new_key = f"{key}_copy_{count}"
        count += 1
    d[new_key] = safe_deepcopy(d[key])
    return d


def add_similar_key_value(d):
    if not d:
        return d
    key = random.choice(list(d.keys()))
    new_key = f"new_{key}"
    count = 1
    while new_key in d:
        new_key = f"new_{key}_{count}"
        count += 1
    d[new_key] = safe_deepcopy(d[key])
    return d


# =========================================================
# str 相关
# =========================================================

def mutate_string(s):
    """
    字符串增强突变：
    - 改数字
    - 改字母
    - 插入字符
    - 删除字符
    - 替换字符
    - 交换字符
    - 交换行
    - 复制行
    - 删除行
    """
    if not isinstance(s, str):
        return s
    if s == "":
        return s

    operations = [
        string_insert_char,
        string_delete_char,
        string_replace_char,
        string_swap_chars,
        string_swap_lines,
        string_mutate_number_token,
        string_duplicate_line,
        string_remove_line,
    ]

    random.shuffle(operations)
    original = s

    for op in operations:
        try:
            result = op(s)
            if not is_empty_result(result) and result != original:
                return result
        except Exception:
            continue

    return s


def string_insert_char(s):
    pos = random.randint(0, len(s))
    ch = random.choice(
        "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ_rgb \n\t"
    )
    return s[:pos] + ch + s[pos:]


def string_delete_char(s):
    if len(s) <= 1:
        return s
    pos = random.randint(0, len(s) - 1)
    return s[:pos] + s[pos + 1:]


def string_replace_char(s):
    if len(s) == 0:
        return s
    pos = random.randint(0, len(s) - 1)
    ch = random.choice(
        "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ_rgb \n\t"
    )
    return s[:pos] + ch + s[pos + 1:]


def string_swap_chars(s):
    if len(s) < 2:
        return s
    i, j = random.sample(range(len(s)), 2)
    chars = list(s)
    chars[i], chars[j] = chars[j], chars[i]
    return "".join(chars)


def string_swap_lines(s):
    lines = s.splitlines()
    if len(lines) < 2:
        return s
    i, j = random.sample(range(len(lines)), 2)
    lines[i], lines[j] = lines[j], lines[i]
    return "\n".join(lines)


def string_mutate_number_token(s):
    matches = list(re.finditer(r'-?\d+(?:\.\d+)?', s))
    if not matches:
        return s

    m = random.choice(matches)
    token = m.group()

    if '.' in token:
        old_num = float(token)
    else:
        old_num = int(token)

    new_num = mutate_number(old_num)

    if isinstance(old_num, int):
        if isinstance(new_num, float) and new_num.is_integer():
            new_num = int(new_num)

    return s[:m.start()] + str(new_num) + s[m.end():]


def string_duplicate_line(s):
    lines = s.splitlines()
    if not lines:
        return s
    idx = random.randint(0, len(lines) - 1)
    lines.insert(idx + 1, lines[idx])
    return "\n".join(lines)


def string_remove_line(s):
    lines = s.splitlines()
    if len(lines) <= 1:
        return s
    idx = random.randint(0, len(lines) - 1)
    lines.pop(idx)
    return "\n".join(lines)


# =========================================================
# number 相关
# =========================================================

def mutate_number(n):
    operations = [
        lambda x: x + 1,
        lambda x: x - 1,
        lambda x: x + random.randint(1, 10),
        lambda x: x - random.randint(1, 10),
        lambda x: x * random.choice([2, 3, -1, 0.5]),
    ]

    random.shuffle(operations)
    original = n

    for op in operations:
        try:
            result = op(n)
            if isinstance(original, int) and isinstance(result, float) and result.is_integer():
                result = int(result)
            if result != original:
                return result
        except Exception:
            continue

    return n


# =========================================================
# 示例
# =========================================================
# if __name__ == "__main__":
#     output1 = [
#         [4, 3, 3, [[1, 2, 2, 'r'], [2, 3, 3, 'g'], [3, 4, 2, 'b']]],
#         [4, 5, 4, [[1, 2, 1, 'r'], [1, 1, 1, 'r'], [2, 1, 1, 'r'], [2, 3, 4, 'g'], [3, 4, 4, 'b']]],
#         [4, 6, 4, [[1, 2, 2, 'r'], [1, 2, 2, 'r'], [2, 3, 3, 'b'], [1, 3, 4, 'r'], [1, 4, 1, 'g'], [3, 4, 4, 'g']]]
#     ]

#     output2 = ["""3
# 2
# 1 2
# 3
# 2 1 3
# 4
# 3 2 3 4"""]

#     output3 = """[1, 2, [3, 4], "abc"]"""

#     print("原始1:", output1)
#     print("突变1:", mutate_output(output1))
#     print()

#     print("原始2:", output2)
#     print("突变2:", mutate_output(output2))
#     print()

#     print("原始3:", output3)
#     print("突变3:", mutate_output(output3))