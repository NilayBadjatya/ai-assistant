def my_decorator(func):
    def wrapper():
        print("***")
        func()
        print("***")
    return wrapper

@my_decorator
def hello():
    print("Hello, world!")

hello() 

""" 
Python internally interprets the code as :
hello = mydecorator(hello)
Remember these three things:
1. func receives the original function.
2. wrapper adds extra functionality.
3. return wrapper returns the modified function.
 """