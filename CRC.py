import random

# --------------------------------------------------
# CRC CALCULATION
# --------------------------------------------------

def xorDiv(d, g):
    # Perform modulo-2 division using XOR.

    while len(d) >= len(g):

        if d[0] == "1":
            result = ""

            for i in range(len(g)):
                if d[i] == g[i]:
                    result += "0"
                else:
                    result += "1"

            d = result[1:] + d[len(g):]

        else:
            d = d[1:]

    return d


def CRC(data, generator):
    # Append zeros to the data.
    data += "0" * (len(generator) - 1)

    # Divide the data by the generator.
    remainder = xorDiv(data, generator)

    # Keep the remainder at a fixed length.
    return remainder.zfill(len(generator) - 1)

# --------------------------------------------------
# VALIDATION
# --------------------------------------------------

def valid_generator(generator):
    if len(generator) < 2:
        return False

    if any(bit not in "01" for bit in generator):
        return False

    if generator[0] != "1" or generator[-1] != "1":
        return False

    return True


def check_codeword(codeword, generator):
    # Divide the complete transmission string by G.
    remainder = xorDiv(codeword, generator)

    return remainder == "" or set(remainder) <= {"0"}

# --------------------------------------------------
# ENCODING
# --------------------------------------------------

def encode_file(generator, dLen, filename):

    if not valid_generator(generator):
        raise ValueError("Invalid generator.")

    if dLen <= 0:
        raise ValueError("Chunk length must be positive.")

    # Read the original file as bytes.
    with open(filename, "rb") as file:
        data = file.read()

    output_filename = filename + ".crc"

    with open(output_filename, "w") as output:

        # First line contains the generator.
        output.write(generator + "\n")

        # Process dLen bytes at a time.
        for i in range(0, len(data), dLen):

            chunk = data[i:i + dLen]

            # Convert the chunk into binary.
            binary = "".join(format(byte, "08b") for byte in chunk)

            # Calculate the CRC remainder.
            remainder = CRC(binary, generator)

            # Append the remainder to the original data.
            transmission = binary + remainder

            output.write(transmission + "\n")

    print("Encoding complete!")
    print("Created:", output_filename)

# --------------------------------------------------
# CORRUPTION
# --------------------------------------------------

def corrupt_file(filename):

    with open(filename, "r") as file:
        lines = file.readlines()

    if len(lines) < 2:
        raise ValueError("Invalid CRC file.")

    generator = lines[0].strip()

    if not valid_generator(generator):
        raise ValueError("Invalid generator.")

    corrupted_lines = [lines[0]]

    for line in lines[1:]:

        bits = list(line.strip())

        if not bits:
            continue

        # Each line has a 1% chance of corruption.
        if random.random() < 0.01:

            # Flip one or more randomly selected bits.
            number_to_flip = random.randint(
                1, min(5, len(bits))
            )

            positions = random.sample(
                range(len(bits)), number_to_flip
            )

            for position in positions:
                if bits[position] == "0":
                    bits[position] = "1"
                else:
                    bits[position] = "0"

        corrupted_lines.append("".join(bits) + "\n")

    output_filename = "corrupt-" + filename

    with open(output_filename, "w") as file:
        file.writelines(corrupted_lines)

    print("Corruption complete!")
    print("Created:", output_filename)

# --------------------------------------------------
# CRC READER
# --------------------------------------------------

def read_crc_file(filename):

    with open(filename, "r") as file:
        lines = file.readlines()

    if len(lines) < 1:
        raise ValueError("Empty CRC file.")

    generator = lines[0].strip()

    if not valid_generator(generator):
        raise ValueError("Invalid generator.")

    print("\nChecking CRC file:", filename)

    errors = 0

    for line_number, line in enumerate(lines[1:], start=2):

        codeword = line.strip()

        if not codeword:
            continue

        if any(bit not in "01" for bit in codeword):
            raise ValueError("Invalid characters on line " + str(line_number))

        if len(codeword) < len(generator):
            raise ValueError("Invalid codeword on line " + str(line_number))

        if check_codeword(codeword, generator):
            print("Line", line_number, ": OK")

        else:
            print("Line", line_number, ": CORRUPTED")
            errors += 1

    print("\nTotal corrupted lines:", errors)

    return errors

# --------------------------------------------------
# TEXT DECODER
# --------------------------------------------------

def decode_file(filename):

    with open(filename, "r") as file:
        lines = file.readlines()

    if not lines:
        raise ValueError("Empty CRC file.")

    generator = lines[0].strip()

    if not valid_generator(generator):
        raise ValueError("Invalid generator.")

    decoded = bytearray()

    remainder_length = len(generator) - 1

    for line_number, line in enumerate(lines[1:], start=2):

        codeword = line.strip()

        if not codeword:
            continue

        if any(bit not in "01" for bit in codeword):
            raise ValueError("Invalid characters on line " + str(line_number))

        if len(codeword) <= remainder_length:
            raise ValueError("Invalid codeword on line " + str(line_number))

        # Check for transmission errors.
        if not check_codeword(codeword, generator):
            raise ValueError(
                "CRC error detected on line " + str(line_number)
            )

        # Remove the CRC remainder.
        data = codeword[:-remainder_length]

        if len(data) % 8 != 0:
            raise ValueError("Invalid data length on line " + str(line_number))

        # Convert the binary data back into bytes.
        for i in range(0, len(data), 8):
            byte = int(data[i:i + 8], 2)
            decoded.append(byte)

    # Convert bytes into the original text.
    try:
        text = decoded.decode("utf-8")
    except UnicodeDecodeError as error:
        raise ValueError("Decoded data is not valid UTF-8.") from error

    print("\nDecoded text:")
    print(text)

# --------------------------------------------------
# GENERATE FIVE CORRUPTED FILES
# --------------------------------------------------

def generate_five_files(filename):

    for i in range(1, 6):

        with open(filename, "r") as file:
            lines = file.readlines()

        if len(lines) < 76:
            raise ValueError(
                "The CRC file must contain at least 75 data lines."
            )

        generator = lines[0].strip()
        corrupted_lines = [lines[0]]

        for line in lines[1:]:

            bits = list(line.strip())

            if not bits:
                continue

            if random.random() < 0.01:

                number_to_flip = random.randint(
                    1, min(5, len(bits))
                )

                positions = random.sample(
                    range(len(bits)), number_to_flip
                )

                for position in positions:
                    bits[position] = (
                        "1" if bits[position] == "0" else "0"
                    )

            corrupted_lines.append("".join(bits) + "\n")

        output_filename = "corrupt-" + str(i) + "-" + filename

        with open(output_filename, "w") as file:
            file.writelines(corrupted_lines)

        print("Created:", output_filename)

    print("\nFive corrupted files generated!")

# --------------------------------------------------
# MAIN MENU
# --------------------------------------------------

def main():

    while True:

        print("\n========== CRC PROGRAM ==========")
        print("1. Encode a text file")
        print("2. Corrupt a CRC file")
        print("3. Check a CRC file")
        print("4. Decode a CRC file")
        print("5. Generate five corrupted files")
        print("6. Exit")

        choice = input("\nChoose an option: ")

        try:

            if choice == "1":

                generator = input("Enter the generator: ")
                dLen = int(input("Enter the chunk size: "))
                filename = input("Enter the filename: ")

                encode_file(generator, dLen, filename)

            elif choice == "2":

                filename = input("Enter the CRC filename: ")
                corrupt_file(filename)

            elif choice == "3":

                filename = input("Enter the CRC filename: ")
                read_crc_file(filename)

            elif choice == "4":

                filename = input("Enter the CRC filename: ")
                decode_file(filename)

            elif choice == "5":

                filename = input("Enter the CRC filename: ")
                generate_five_files(filename)

            elif choice == "6":

                print("Goodbye!")
                break

            else:

                print("Invalid choice.")

        except (OSError, ValueError) as error:

            print("Error:", error)

if __name__ == "__main__":
    main()