"""
基础练习 2: 控制流程
学习目标: 掌握条件语句、循环语句的使用
"""

def exercise_2_1():
    """
    练习 2.1: 条件语句
    使用 if-elif-else 语句进行条件判断
    """
    print("=== 练习 2.1: 条件语句 ===")
    
    def grade_classifier(score):
        """
        根据分数判断等级
        90-100: A
        80-89: B
        70-79: C
        60-69: D
        0-59: F
        """
        # TODO: 实现分数等级判断逻辑
        if score >= 90:
            return "A"
        elif score >= 80:
            return "B"
        elif score >= 70:
            return "C"
        elif score >= 60:
            return "D"
        else:
            return "F"
    
    # 测试分数等级判断
    test_scores = [95, 85, 75, 65, 55]
    for score in test_scores:
        grade = grade_classifier(score)
        print(f"分数 {score} -> 等级 {grade}")


def exercise_2_2():
    """
    练习 2.2: for 循环
    使用 for 循环处理列表和字符串
    """
    print("\n=== 练习 2.2: for 循环 ===")
    
    # 1. 计算列表中所有数字的和
    numbers = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    # TODO: 使用 for 循环计算总和
    total = 0
    for num in numbers:
        total += num
    print(f"数字列表 {numbers} 的总和: {total}")
    
    # 2. 统计字符串中元音字母的数量
    text = "Hello World Python Programming"
    # TODO: 统计元音字母数量
    vowels = "aeiouAEIOU"
    vowel_count = 0
    for char in text:
        if char in vowels:
            vowel_count += 1
    print(f"字符串 '{text}' 中元音字母数量: {vowel_count}")
    
    # 3. 使用 range() 生成数字序列
    # TODO: 打印 1 到 10 的平方数
    print("1到10的平方数:")
    for i in range(1, 11):
        print(f"{i}² = {i**2}")


def exercise_2_3():
    """
    练习 2.3: while 循环
    使用 while 循环实现特定功能
    """
    print("\n=== 练习 2.3: while 循环 ===")
    
    # 1. 计算阶乘
    def factorial(n):
        """计算 n 的阶乘"""
        # TODO: 使用 while 循环计算阶乘
        result = 1
        i = 1
        while i <= n:
            result *= i
            i += 1
        return result
    
    # 测试阶乘函数
    for n in [1, 2, 3, 4, 5]:
        print(f"{n}! = {factorial(n)}")
    
    # 2. 猜数字游戏
    import random
    target = random.randint(1, 100)
    attempts = 0
    max_attempts = 10
    
    print(f"\n猜数字游戏 (1-100, 最多{max_attempts}次机会):")
    
    # TODO: 实现猜数字游戏的 while 循环逻辑
    while attempts < max_attempts:
        try:
            guess = int(input(f"第{attempts + 1}次猜测 (1-100): "))
            attempts += 1
            
            if guess < target:
                print("太小了！")
            elif guess > target:
                print("太大了！")
            else:
                print(f"恭喜！猜对了！用了{attempts}次机会。")
                break
        except ValueError:
            print("请输入有效的数字！")
    else:
        print(f"游戏结束！正确答案是 {target}")


def exercise_2_4():
    """
    练习 2.4: 循环控制语句
    使用 break, continue, pass 语句
    """
    print("\n=== 练习 2.4: 循环控制语句 ===")
    
    # 1. 使用 break 找到第一个能被7整除的数
    numbers = [1, 3, 5, 7, 9, 11, 13, 14, 15, 16]
    # TODO: 使用 for 循环和 break 找到第一个能被7整除的数
    for num in numbers:
        if num % 7 == 0:
            print(f"找到第一个能被7整除的数: {num}")
            break
    
    # 2. 使用 continue 跳过偶数，只打印奇数
    print("1到20中的奇数:")
    # TODO: 使用 for 循环和 continue 只打印奇数
    for i in range(1, 21):
        if i % 2 == 0:
            continue
        print(i, end=" ")
    print()  # 换行
    
    # 3. 使用 pass 作为占位符
    def incomplete_function():
        # TODO: 这里将来会实现一些功能，现在用 pass 占位
        pass
    
    print("incomplete_function 已定义（使用 pass 占位）")


if __name__ == "__main__":
    # 运行所有练习
    exercise_2_1()
    exercise_2_2()
    exercise_2_3()
    exercise_2_4()
    
    print("\n🎉 基础练习 2 完成！")

