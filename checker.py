
from src.data_loader import load_csv, explore_data
from src.data_validation import validate_data


def main():

    print("\nPROJECT DATA CHECKER")
    print("--------------------")

    file_path = input(
        "Enter your CSV file path: "
    )

    try:
        data = load_csv(file_path)

        explore_data(data)

        is_valid, messages = validate_data(data)

        print("\nValidation Results:")

        for message in messages:
            print("-", message)

        if is_valid:
            print("\nDataset is valid.")

        else:
            print("\nDataset contains errors.")

    except Exception as error:
        print(f"\nERROR: {error}")


if __name__ == "__main__":
    main()
