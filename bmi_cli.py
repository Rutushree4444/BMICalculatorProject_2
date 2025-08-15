import sys

#define who bmi categories:
WHO_CATEGORIES = [
    (0, 18.5, "Underweight"),
    (18.5, 25, "Normal weight"),
    (25, 30, "Overweight"),
    (30, 35, "Obesity Class I"),
    (35, 40, "Obesity Class II"),
    (40, float('inf'), "Obesity Class III"),
]

#input & validation 
def get_float(prompt, min_val, max_val):
    while True:
        try:
            value = float(input(prompt))
            if min_val <= value <= max_val:
                return value
            print(f"Enter a value between {min_val} and {max_val}")
        except ValueError:
            print("Invalid input. Enter a number.")
        except (EOFError, KeyboardInterrupt):
            sys.exit("Goodbye!")

#bmi calculation & categorization
def calc_bmi(weight, height):
    return weight / (height ** 2)

def categorize(bmi):
    for low, high, label in WHO_CATEGORIES:
        if low <= bmi < high:
            return label
        
#main program loop        
def main():
    print("=== BMI Calculator ===")
    while True:
        weight = get_float("Enter weight (kg): ", 10, 400)
        height = get_float("Enter height (m): ", 0.5, 2.5)
        bmi = calc_bmi(weight, height)
        print(f"Your BMI: {bmi:.1f}")
        print(f"Category: {categorize(bmi)}")
        if input("Calculate again? (y/n): ").lower() != "y":
            break

if __name__ == "__main__":
    main()

    