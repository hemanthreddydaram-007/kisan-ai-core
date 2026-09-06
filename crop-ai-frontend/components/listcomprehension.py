numbers = [1, 2, 3, 4, 5, 6]
numbers=[i*i for i in numbers ]
print(numbers)
numbers=[i*i*i for i in numbers]
print(numbers)
numbers=[i for i in numbers if i%2==0]
print(numbers)