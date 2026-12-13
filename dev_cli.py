"""First command-line demonstration of Pycobuddy Demo."""

from pycobuddy_core.langpack import LangPack


def main():
    # Load the English language pack.
    pack = LangPack.load("en-kid")

    # Request the generic explanation.
    explanation = pack.explain_key(
        "generic",
        {"line": 1}
    )

    # Display the result in the terminal.
    print("\n=== Code Detective ===\n")

    print(f"{explanation.emoji} General clue")

    print("\nWhere to look:")
    print(explanation.clue_location)

    print("\nWhat happened:")
    print(explanation.what_happened)

    print("\nWhat to try:")
    print(explanation.how_to_investigate)

    if explanation.example_bad:
        print("\nNot quite:")
        print(explanation.example_bad)

    if explanation.example_good:
        print("\nBetter:")
        print(explanation.example_good)


if __name__ == "__main__":
    main()
