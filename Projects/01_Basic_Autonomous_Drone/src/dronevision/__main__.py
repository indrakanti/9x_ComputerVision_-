from dronevision.basics import target_percentage


def main() -> None:
    print(f"Target coverage: {target_percentage(30, 100):.1f}%")


if __name__ == "__main__":
    main()
