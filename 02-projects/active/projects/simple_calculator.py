"""
简单计算器项目
一个基础的命令行计算器，支持基本数学运算
"""

def add(a, b):
    """加法运算"""
    return a + b

def subtract(a, b):
    """减法运算"""
    return a - b

def multiply(a, b):
    """乘法运算"""
    return a * b

def divide(a, b):
    """除法运算"""
    if b == 0:
        raise ValueError("除数不能为零！")
    return a / b

def power(a, b):
    """幂运算"""
    return a ** b

def calculator():
    """主计算器函数"""
    print("=== 简单计算器 ===")
    print("支持的运算:")
    print("1. 加法 (+)")
    print("2. 减法 (-)")
    print("3. 乘法 (*)")
    print("4. 除法 (/)")
    print("5. 幂运算 (**)")
    print("6. 退出 (q)")
    
    while True:
        try:
            # 获取用户输入
            choice = input("\n请选择运算 (1-6 或 q 退出): ").strip()
            
            if choice.lower() == 'q':
                print("感谢使用计算器！再见！")
                break
            
            if choice not in ['1', '2', '3', '4', '5']:
                print("无效选择，请重新输入！")
                continue
            
            # 获取操作数
            num1 = float(input("请输入第一个数字: "))
            num2 = float(input("请输入第二个数字: "))
            
            # 执行运算
            if choice == '1':
                result = add(num1, num2)
                operation = '+'
            elif choice == '2':
                result = subtract(num1, num2)
                operation = '-'
            elif choice == '3':
                result = multiply(num1, num2)
                operation = '*'
            elif choice == '4':
                result = divide(num1, num2)
                operation = '/'
            elif choice == '5':
                result = power(num1, num2)
                operation = '**'
            
            # 显示结果
            print(f"结果: {num1} {operation} {num2} = {result}")
            
        except ValueError as e:
            print(f"输入错误: {e}")
        except Exception as e:
            print(f"计算错误: {e}")
        
        # 询问是否继续
        continue_calc = input("是否继续计算？(y/n): ").strip().lower()
        if continue_calc != 'y':
            print("感谢使用计算器！再见！")
            break

def main():
    """主函数"""
    try:
        calculator()
    except KeyboardInterrupt:
        print("\n\n程序被用户中断。再见！")
    except Exception as e:
        print(f"程序出现错误: {e}")

if __name__ == "__main__":
    main()

