"""
基础练习 1: 变量和数据类型
学习目标: 理解Python的基本数据类型和变量使用
"""

def exercise_1_1():
    """
    练习 1.1: 基本数据类型
    创建不同类型的变量并打印它们的类型
    """
    print("=== 练习 1.1: 基本数据类型 ===")
    
    # TODO: 创建以下变量并打印它们的类型
    # 1. 整数变量 age，值为 25
    # 2. 浮点数变量 height，值为 1.75
    # 3. 字符串变量 name，值为 "张三"
    # 4. 布尔变量 is_student，值为 True
    # 5. 列表变量 hobbies，值为 ["读书", "游泳", "编程"]
    
    # 你的代码在这里
    age = 25
    height = 1.75
    name = "张三"
    is_student = True
    hobbies = ["读书", "游泳", "编程"]
    
    print(f"age: {age}, 类型: {type(age)}")
    print(f"height: {height}, 类型: {type(height)}")
    print(f"name: {name}, 类型: {type(name)}")
    print(f"is_student: {is_student}, 类型: {type(is_student)}")
    print(f"hobbies: {hobbies}, 类型: {type(hobbies)}")


def exercise_1_2():
    """
    练习 1.2: 类型转换
    练习不同数据类型之间的转换
    """
    print("\n=== 练习 1.2: 类型转换 ===")
    
    # TODO: 完成以下类型转换
    # 1. 将字符串 "123" 转换为整数
    # 2. 将整数 456 转换为字符串
    # 3. 将浮点数 3.14 转换为整数
    # 4. 将字符串 "3.14" 转换为浮点数
    
    # 你的代码在这里
    str_to_int = int("123")
    int_to_str = str(456)
    float_to_int = int(3.14)
    str_to_float = float("3.14")
    
    print(f"'123' -> int: {str_to_int}")
    print(f"456 -> str: {int_to_str}")
    print(f"3.14 -> int: {float_to_int}")
    print(f"'3.14' -> float: {str_to_float}")


def exercise_1_3():
    """
    练习 1.3: 字符串操作
    练习字符串的基本操作
    """
    print("\n=== 练习 1.3: 字符串操作 ===")
    
    text = "  Python编程很有趣  "
    
    # TODO: 对字符串 text 进行以下操作
    # 1. 去除首尾空格
    # 2. 转换为大写
    # 3. 转换为小写
    # 4. 计算字符串长度
    # 5. 检查是否包含 "Python"
    
    # 你的代码在这里
    stripped = text.strip()
    upper_case = text.upper()
    lower_case = text.lower()
    length = len(text)
    contains_python = "Python" in text
    
    print(f"原字符串: '{text}'")
    print(f"去除空格: '{stripped}'")
    print(f"大写: '{upper_case}'")
    print(f"小写: '{lower_case}'")
    print(f"长度: {length}")
    print(f"包含'Python': {contains_python}")


def exercise_1_4():
    """
    练习 1.4: 列表操作
    练习列表的基本操作
    """
    print("\n=== 练习 1.4: 列表操作 ===")
    
    numbers = [1, 2, 3, 4, 5]
    
    # TODO: 对列表 numbers 进行以下操作
    # 1. 添加数字 6 到列表末尾
    # 2. 在索引 0 处插入数字 0
    # 3. 删除索引 2 的元素
    # 4. 反转列表
    # 5. 计算列表长度
    
    # 你的代码在这里
    numbers.append(6)
    numbers.insert(0, 0)
    del numbers[2]
    numbers.reverse()
    length = len(numbers)
    
    print(f"操作后的列表: {numbers}")
    print(f"列表长度: {length}")


if __name__ == "__main__":
    # 运行所有练习
    exercise_1_1()
    exercise_1_2()
    exercise_1_3()
    exercise_1_4()
    
    print("\n🎉 基础练习 1 完成！")

