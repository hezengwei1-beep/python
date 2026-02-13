"""
基础练习 3: 函数和模块
学习目标: 掌握函数定义、参数传递、模块导入等概念
"""

import math
import random
from datetime import datetime

def exercise_3_1():
    """
    练习 3.1: 基本函数定义和调用
    创建简单的函数并调用它们
    """
    print("=== 练习 3.1: 基本函数定义和调用 ===")
    
    # TODO: 定义一个函数 greet，接受一个参数 name，返回问候语
    def greet(name):
        return f"你好，{name}！"
    
    # TODO: 定义一个函数 add_numbers，接受两个参数，返回它们的和
    def add_numbers(a, b):
        return a + b
    
    # TODO: 定义一个函数 is_even，接受一个数字参数，返回是否为偶数
    def is_even(number):
        return number % 2 == 0
    
    # 测试函数
    print(greet("张三"))
    print(f"5 + 3 = {add_numbers(5, 3)}")
    print(f"4是偶数吗？{is_even(4)}")
    print(f"7是偶数吗？{is_even(7)}")


def exercise_3_2():
    """
    练习 3.2: 函数参数
    练习默认参数、关键字参数、可变参数
    """
    print("\n=== 练习 3.2: 函数参数 ===")
    
    # TODO: 定义一个函数 create_profile，使用默认参数
    def create_profile(name, age, city="北京", occupation="学生"):
        return {
            "姓名": name,
            "年龄": age,
            "城市": city,
            "职业": occupation
        }
    
    # TODO: 定义一个函数 calculate_average，使用可变参数
    def calculate_average(*numbers):
        if not numbers:
            return 0
        return sum(numbers) / len(numbers)
    
    # TODO: 定义一个函数 print_info，使用关键字参数
    def print_info(**kwargs):
        for key, value in kwargs.items():
            print(f"{key}: {value}")
    
    # 测试函数
    profile1 = create_profile("李四", 25)
    profile2 = create_profile("王五", 30, "上海", "工程师")
    print("个人资料1:", profile1)
    print("个人资料2:", profile2)
    
    print(f"平均分: {calculate_average(85, 90, 78, 92)}")
    print(f"空列表平均分: {calculate_average()}")
    
    print_info(姓名="赵六", 年龄=28, 爱好="编程")


def exercise_3_3():
    """
    练习 3.3: 模块导入和使用
    练习导入和使用Python标准库模块
    """
    print("\n=== 练习 3.3: 模块导入和使用 ===")
    
    # 使用 math 模块
    print(f"π的值: {math.pi}")
    print(f"√16 = {math.sqrt(16)}")
    print(f"2的3次方 = {math.pow(2, 3)}")
    print(f"向上取整 3.7 = {math.ceil(3.7)}")
    print(f"向下取整 3.7 = {math.floor(3.7)}")
    
    # 使用 random 模块
    print(f"随机整数 (1-10): {random.randint(1, 10)}")
    print(f"随机浮点数 (0-1): {random.random()}")
    
    numbers = [1, 2, 3, 4, 5]
    random.shuffle(numbers)
    print(f"打乱后的列表: {numbers}")
    print(f"随机选择: {random.choice(numbers)}")
    
    # 使用 datetime 模块
    now = datetime.now()
    print(f"当前时间: {now}")
    print(f"年份: {now.year}")
    print(f"月份: {now.month}")
    print(f"日期: {now.day}")
    print(f"格式化时间: {now.strftime('%Y-%m-%d %H:%M:%S')}")


def exercise_3_4():
    """
    练习 3.4: 作用域和变量
    理解局部变量和全局变量的概念
    """
    print("\n=== 练习 3.4: 作用域和变量 ===")
    
    # 全局变量
    global_var = "我是全局变量"
    
    def test_scope():
        # 局部变量
        local_var = "我是局部变量"
        print(f"在函数内部: {local_var}")
        print(f"在函数内部访问全局变量: {global_var}")
        
        # 修改全局变量
        global global_var
        global_var = "全局变量已被修改"
    
    def test_scope2():
        # 这里无法访问 local_var，因为它是 test_scope 的局部变量
        print(f"在另一个函数中访问全局变量: {global_var}")
    
    print(f"函数调用前: {global_var}")
    test_scope()
    print(f"函数调用后: {global_var}")
    test_scope2()


def exercise_3_5():
    """
    练习 3.5: 递归函数
    练习递归函数的概念和实现
    """
    print("\n=== 练习 3.5: 递归函数 ===")
    
    # TODO: 实现递归阶乘函数
    def factorial_recursive(n):
        if n <= 1:
            return 1
        return n * factorial_recursive(n - 1)
    
    # TODO: 实现递归斐波那契函数
    def fibonacci_recursive(n):
        if n <= 1:
            return n
        return fibonacci_recursive(n - 1) + fibonacci_recursive(n - 2)
    
    # TODO: 实现递归求和函数
    def sum_recursive(numbers):
        if not numbers:
            return 0
        return numbers[0] + sum_recursive(numbers[1:])
    
    # 测试递归函数
    print(f"5的阶乘: {factorial_recursive(5)}")
    
    print("斐波那契数列前10项:")
    for i in range(10):
        print(f"F({i}) = {fibonacci_recursive(i)}")
    
    test_numbers = [1, 2, 3, 4, 5]
    print(f"列表 {test_numbers} 的递归求和: {sum_recursive(test_numbers)}")


def exercise_3_6():
    """
    练习 3.6: 函数式编程基础
    练习 lambda 函数和内置函数
    """
    print("\n=== 练习 3.6: 函数式编程基础 ===")
    
    # Lambda 函数
    square = lambda x: x ** 2
    add = lambda x, y: x + y
    is_positive = lambda x: x > 0
    
    print(f"5的平方: {square(5)}")
    print(f"3 + 7 = {add(3, 7)}")
    print(f"5是正数吗？{is_positive(5)}")
    print(f"-3是正数吗？{is_positive(-3)}")
    
    # 使用内置函数
    numbers = [1, -2, 3, -4, 5, -6]
    
    # filter 函数
    positive_numbers = list(filter(is_positive, numbers))
    print(f"正数: {positive_numbers}")
    
    # map 函数
    squared_numbers = list(map(square, numbers))
    print(f"平方数: {squared_numbers}")
    
    # 列表推导式 vs map/filter
    positive_squared = [x**2 for x in numbers if x > 0]
    print(f"正数的平方 (列表推导式): {positive_squared}")
    
    # 使用 lambda 和内置函数
    result = list(map(lambda x: x**2, filter(lambda x: x > 0, numbers)))
    print(f"正数的平方 (map+filter): {result}")


if __name__ == "__main__":
    # 运行所有练习
    exercise_3_1()
    exercise_3_2()
    exercise_3_3()
    exercise_3_4()
    exercise_3_5()
    exercise_3_6()
    
    print("\n🎉 基础练习 3 完成！")

