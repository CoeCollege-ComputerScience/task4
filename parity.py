import random

def encode_pair(first_byte, second_byte):
    bits = format(first_byte, "08b") + format(second_byte, "08b")

    rows = [bits[i:i + 4] for i in range(0, 16, 4)]

    horizontal = ""
    for row in rows:
        horizontal += str(row.count("1") % 2)

    vertical = ""
    for column in range(4):
        total = sum(int(row[column]) for row in rows)
        vertical += str(total % 2)

    return bits + horizontal + vertical


def encode_file(filename):
    with open(filename, "rb") as file:
        data = file.read()

    encoded = ""

    if len(data) % 2 != 0:
        data += b"\x00"

    for i in range(0, len(data), 2):
        encoded += encode_pair(data[i], data[i + 1])

    output_filename = filename + ".2dp"

    with open(output_filename, "w") as file:
        file.write(encoded)

    print("Encoded file created:", output_filename)

def decode_block(block):
    data = list(map(int, block[:16]))
    horizontal = list(map(int, block[16:20]))
    vertical = list(map(int, block[20:24]))

    bad_rows = []

    for row in range(4):
        row_bits = data[row * 4:row * 4 + 4]
        if (sum(row_bits) + horizontal[row]) % 2 != 0:
            bad_rows.append(row)

    bad_columns = []

    for column in range(4):
        total = sum(data[row * 4 + column] for row in range(4))

        if (total + vertical[column]) % 2 != 0:
            bad_columns.append(column)

    if len(bad_rows) == 1 and len(bad_columns) == 1:
        position = bad_rows[0] * 4 + bad_columns[0]
        data[position] = 1 - data[position]

    elif len(bad_rows) == 1 and len(bad_columns) == 0:
        pass

    elif len(bad_rows) == 0 and len(bad_columns) == 1:
        pass

    elif len(bad_rows) == 0 and len(bad_columns) == 0:
        pass

    else:
        raise ValueError("Multiple bit errors detected.")

    first_byte = int("".join(map(str, data[:8])), 2)
    second_byte = int("".join(map(str, data[8:])), 2)

    return bytes([first_byte, second_byte])


def decode_file(filename):
    with open(filename, "r") as file:
        encoded = file.read()

    if any(bit not in "01" for bit in encoded):
        raise ValueError("File contains invalid binary characters.")

    if len(encoded) % 24 != 0:
        raise ValueError("Invalid encoded file length.")

    decoded = bytearray()

    for i in range(0, len(encoded), 24):
        block = encoded[i:i + 24]
        decoded.extend(decode_block(block))

    if decoded and decoded[-1] == 0:
        decoded.pop()

    try:
        return decoded.decode("ascii")
    except UnicodeDecodeError:
        raise ValueError("Decoded data is not valid ASCII text.")



def corrupt_file(filename, probability=0.25, output_filename=None):
    if not 0 <= probability <= 1:
        raise ValueError("Probability must be between 0 and 1.")

    with open(filename, "r") as file:
        data = list(file.read())

    if any(bit not in "01" for bit in data):
        raise ValueError("File contains invalid binary characters.")

    if len(data) % 24 != 0:
        raise ValueError("Invalid encoded file length.")

    for i in range(0, len(data), 24):
        if random.random() < probability:
            position = random.randint(i, i + 23)

            if data[position] == "0":
                data[position] = "1"
            else:
                data[position] = "0"

    corrupted = "".join(data)

    if output_filename is None:
        output_filename = filename + ".corrupt"

    with open(output_filename, "w") as file:
        file.write(corrupted)

    print("Corrupted file created:", output_filename)

def main():
    print("\n2D PARITY PROGRAM")
    print("-----------------")
    print("1. Encode a text file")
    print("2. Decode a .2dp file")
    print("3. Corrupt a .2dp file")
    print("4. Exit")

    choice = input("\nChoose an option: ")

    try:
        if choice == "1":
            filename = input("Enter the text filename: ")
            encode_file(filename)

        elif choice == "2":
            filename = input("Enter the .2dp filename: ")
            result = decode_file(filename)
            print("\nDecoded text:")
            print(result)

        elif choice == "3":
            filename = input("Enter the .2dp filename: ")
            corrupt_file(filename)

        elif choice == "4":
            print("Goodbye!")

        else:
            print("Invalid choice.")

    except (OSError, ValueError) as error:
        print("Error:", error)


if __name__ == "__main__":
    main()