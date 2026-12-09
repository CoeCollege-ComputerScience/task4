
# --------------------------------------------------
# ENCODING
# --------------------------------------------------

def encode_nibble(data):
    # Convert a 4-bit number into an 8-bit Hamming code.

    bits = [0] * 9

    # Place the data bits in positions 3, 5, 6, and 7.
    bits[3] = (data >> 3) & 1
    bits[5] = (data >> 2) & 1
    bits[6] = (data >> 1) & 1
    bits[7] = data & 1

    # Calculate the three parity bits.
    bits[1] = bits[3] ^ bits[5] ^ bits[7]
    bits[2] = bits[3] ^ bits[6] ^ bits[7]
    bits[4] = bits[5] ^ bits[6] ^ bits[7]

    # Calculate the overall parity bit.
    bits[8] = 0
    for i in range(1, 8):
        bits[8] ^= bits[i]

    # Return all eight bits as a string.
    return "".join(str(bits[i]) for i in range(1, 9))


def encode_file(filename):
    # Read the original text file.
    with open(filename, "rb") as file:
        data = file.read()

    encoded = ""

    # Encode every byte as two Hamming codewords.
    for byte in data:
        first_half = byte >> 4
        second_half = byte & 15

        encoded += encode_nibble(first_half)
        encoded += encode_nibble(second_half)

    # Create the output filename.
    output_filename = filename + ".ham"

    # Write one continuous stream of binary characters.
    with open(output_filename, "w") as file:
        file.write(encoded)

    print("Encoding complete!")
    print("Output file:", output_filename)


# --------------------------------------------------
# DECODING
# --------------------------------------------------

def decode_nibble(code):
    # Convert the received code into a list of bits.
    bits = [0] + [int(bit) for bit in code]

    # Recalculate the three parity checks.
    p1 = bits[1] ^ bits[3] ^ bits[5] ^ bits[7]
    p2 = bits[2] ^ bits[3] ^ bits[6] ^ bits[7]
    p3 = bits[4] ^ bits[5] ^ bits[6] ^ bits[7]

    # Determine the position of a possible error.
    error_position = p1 + (p2 * 2) + (p3 * 4)

    # Check the overall parity.
    overall = 0

    for i in range(1, 9):
        overall ^= bits[i]

    # Correct a single-bit error.
    if error_position != 0 and overall == 1:
        bits[error_position] ^= 1
        print("Corrected error at bit position", error_position)

    elif error_position == 0 and overall == 1:
        bits[8] ^= 1
        print("Corrected error at bit position 8")

    # Detect multiple errors.
    elif error_position != 0 and overall == 0:
        raise ValueError("Multiple errors detected in one codeword.")

    # Extract the original four data bits.
    data = (
        (bits[3] << 3)
        | (bits[5] << 2)
        | (bits[6] << 1)
        | bits[7]
    )

    return data


def decode_file(filename):
    # Read the encoded file.
    with open(filename, "r") as file:
        encoded = file.read()

    # Check that the file contains only binary characters.
    if any(bit not in "01" for bit in encoded):
        raise ValueError("File contains invalid characters.")

    # Every original byte requires two 8-bit codewords.
    if len(encoded) % 16 != 0:
        raise ValueError("Invalid Hamming file length.")

    decoded = bytearray()

    # Process the encoded data 16 bits at a time.
    for i in range(0, len(encoded), 16):
        first_code = encoded[i:i + 8]
        second_code = encoded[i + 8:i + 16]

        first_half = decode_nibble(first_code)
        second_half = decode_nibble(second_code)

        # Recombine the two halves into the original byte.
        original_byte = (first_half << 4) | second_half

        decoded.append(original_byte)

    # Convert the recovered bytes into text.
    try:
        text = decoded.decode("utf-8")
    except UnicodeDecodeError:
        raise ValueError("Decoded data is not valid UTF-8.")

    print("\nDecoded text:")
    print(text)


# --------------------------------------------------
# HAMMING CODE ENUMERATION
# --------------------------------------------------

def get_hamming_codes():
    # Generate all possible 4-bit data combinations.
    codes = []

    for i in range(16):
        codes.append(encode_nibble(i))

    return codes


def calculate_distance(code1, code2):
    # Count the number of positions where the codes differ.
    distance = 0

    for i in range(len(code1)):
        if code1[i] != code2[i]:
            distance += 1

    return distance


def enumerate_codes():
    codes = get_hamming_codes()

    print("\nAll valid Hamming codes:\n")

    for i in range(len(codes)):
        print(format(i, "04b"), "->", codes[i])

    # Compare the first code against the other 15.
    chosen_code = codes[0]

    print("\nHamming distances from", chosen_code)

    for code in codes[1:]:
        distance = calculate_distance(chosen_code, code)
        print(code, "Distance:", distance)

    # Check the minimum distance across all codewords.
    minimum_distance = 8

    for i in range(len(codes)):
        for j in range(i + 1, len(codes)):
            distance = calculate_distance(codes[i], codes[j])

            if distance < minimum_distance:
                minimum_distance = distance

    print("\nMinimum Hamming distance:", minimum_distance)


# --------------------------------------------------
# CORRUPTION TESTING
# --------------------------------------------------

def corrupt_file(filename):
    # Read an existing Hamming file.
    with open(filename, "r") as file:
        encoded = list(file.read())

    if not encoded:
        print("The file is empty.")
        return

    if any(bit not in "01" for bit in encoded):
        raise ValueError("File contains invalid characters.")

    if len(encoded) % 8 != 0:
        raise ValueError("Invalid Hamming file length.")

    print("Total bits in file:", len(encoded))

    position = int(input("Enter the bit position to corrupt (starting at 1): "))

    if position < 1 or position > len(encoded):
        print("Invalid position.")
        return

    # Flip the selected bit.
    index = position - 1

    if encoded[index] == "0":
        encoded[index] = "1"
    else:
        encoded[index] = "0"

    # Save the corrupted version separately.
    output_filename = filename + ".corrupt"

    with open(output_filename, "w") as file:
        file.write("".join(encoded))

    print("Corruption complete!")
    print("Corrupted file:", output_filename)


# --------------------------------------------------
# MAIN MENU
# --------------------------------------------------

def main():

    while True:

        print("\n========== HAMMING CODES ==========")
        print("1. Encode a text file")
        print("2. Decode a Hamming file")
        print("3. Enumerate Hamming codes")
        print("4. Corrupt a Hamming file")
        print("5. Exit")

        choice = input("\nChoose an option: ")

        try:

            if choice == "1":
                filename = input("Enter the text filename: ")
                encode_file(filename)

            elif choice == "2":
                filename = input("Enter the Hamming filename: ")
                decode_file(filename)

            elif choice == "3":
                enumerate_codes()

            elif choice == "4":
                filename = input("Enter the Hamming filename: ")
                corrupt_file(filename)

            elif choice == "5":
                print("Goodbye!")
                break

            else:
                print("Invalid choice. Try again.")

        except (OSError, ValueError) as error:
            print("Error:", error)


if __name__ == "__main__":
    main()