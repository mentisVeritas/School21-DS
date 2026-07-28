def main():
    class Must_Read:
        with open('data.csv') as f:
            print(f.read())

    Must_Read


if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print(f"Error: {e}")
        exit(1)
