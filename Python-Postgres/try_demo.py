try:
    number = int("abc")
    print("Converted:", number)
except ValueError:
    print("That wasn't a number.")
finally:
    print("This line ALWAYS runs.")