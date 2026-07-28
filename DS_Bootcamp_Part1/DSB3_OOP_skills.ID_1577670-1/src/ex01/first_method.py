def main():
    class Research:
        def file_reader(self):
            with open('data.csv') as f:
                return f.read()

    r = Research()
    print(r.file_reader())


if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print(f"Error: {e}")
        exit(1)
