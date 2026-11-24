def count_up(limit):
    print("starting")
    n = 1
    while n <= limit:
        yield n
        n += 1
    print("done")


for number in count_up(3):
    print("got", number)