from mycrypto.sha256 import sha256

def count_different_bits(hash1, hash2):
    difference = int(hash1, 16) ^ int(hash2, 16)
    count = 0
    while difference > 0:
        if difference % 2 == 1:
            count += 1
        difference = difference // 2
    return count

if __name__ == "__main__":
    text1 = input("First text: ")
    text2 = input("Second text: ")
    hash1 = sha256(text1)
    hash2 = sha256(text2)
    print(hash1)
    print(hash2)
    print("Changed bits:", count_different_bits(hash1, hash2), "of 256")