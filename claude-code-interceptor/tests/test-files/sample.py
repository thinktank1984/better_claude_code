# Sample Python file for testing Claude Code interception

def calculate_sum(a, b):
    return a + b

def calculate_product(x, y):
    return x * y

class Calculator:
    def __init__(self):
        self.result = 0
    
    def add(self, value):
        self.result += value
        return self.result
    
    def multiply(self, value):
        self.result *= value
        return self.result

def main():
    calc = Calculator()
    result1 = calculate_sum(5, 3)
    result2 = calculate_product(4, 6)
    print(f"Sum: {result1}, Product: {result2}")

if __name__ == "__main__":
    main()