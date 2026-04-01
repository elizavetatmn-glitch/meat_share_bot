from parser_logic import parse_meat_list

def test_parsing():
    test_cases = [
        {
            "input": "Meat RM 50 (1.0-1.2 kg)",
            "expected": [{"name": "Meat", "price": 50, "avg_weight": 1.1}]
        },
        {
            "input": "- Chicken RM 30 (2kg)\n* Beef RM 80 (1.5-2.0kg)",
            "expected": [
                {"name": "Chicken", "price": 30, "avg_weight": 2.0},
                {"name": "Beef", "price": 80, "avg_weight": 1.75}
            ]
        },
        {
            "input": "Pork RM 45",
            "expected": [{"name": "Pork", "price": 45, "avg_weight": 0}]
        },
        {
            "input": "Some random text RM 20 (invalid)",
            "expected": [{"name": "Some random text", "price": 20, "avg_weight": 0}]
        }
    ]
    
    for i, case in enumerate(test_cases):
        result = parse_meat_list(case["input"])
        print(f"Test case {i+1}:")
        print(f"  Input: {case['input']!r}")
        print(f"  Result: {result}")
        assert result == case["expected"], f"Expected {case['expected']}, but got {result}"
        print("  Status: PASSED")

if __name__ == "__main__":
    try:
        test_parsing()
        print("\nAll tests passed successfully!")
    except AssertionError as e:
        print(f"\nTest failed: {e}")
