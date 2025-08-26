// Sample JavaScript file for testing Claude Code interception

function calculateSum(a, b) {
    return a + b;
}

function calculateProduct(x, y) {
    return x * y;
}

class Calculator {
    constructor() {
        this.result = 0;
    }
    
    add(value) {
        this.result += value;
        return this.result;
    }
    
    multiply(value) {
        this.result *= value;
        return this.result;
    }
}

function main() {
    const calc = new Calculator();
    const result1 = calculateSum(5, 3);
    const result2 = calculateProduct(4, 6);
    console.log(`Sum: ${result1}, Product: ${result2}`);
}

if (require.main === module) {
    main();
}