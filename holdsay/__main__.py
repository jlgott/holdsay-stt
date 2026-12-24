from holdsay.main import run


def main() -> None:
    try:
        run(show_icon=True)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
