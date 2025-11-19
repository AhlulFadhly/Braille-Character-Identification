import re
from collections import Counter

def words(text): 
    return re.findall(r'\w+', text.lower())

# Membaca file kamus
WORDS = Counter(words(open('./kata.txt').read()))

def P(word, N=sum(WORDS.values())):
    return WORDS[word] / N

# Huruf yang sering tertukar
confusion_pairs = {
    'e': ['i'], 'i': ['e'],
    'd': ['f'], 'f': ['d'],
    'h': ['j'], 'j': ['h'],
    'r': ['w'], 'w': ['r'],
}

# Fungsi edits1 dibagi dua: custom dan umum
def edits1_custom(word):
    splits = [(word[:i], word[i:]) for i in range(len(word) + 1)]
    custom_replaces = [
        L + alt + R[1:]
        for L, R in splits if R and R[0] in confusion_pairs
        for alt in confusion_pairs[R[0]]
    ]
    return set(custom_replaces)

def edits1_general(word):
    letters = 'abcdefghijklmnopqrstuvwxyz'
    splits = [(word[:i], word[i:]) for i in range(len(word) + 1)]
    inserts = [L + c + R for L, R in splits for c in letters]
    deletes = [L + R[1:] for L, R in splits if R]
    replaces = [L + c + R[1:] for L, R in splits if R for c in letters]
    return set( inserts + deletes + replaces )
 
def edits2(word):
    return (e2 for e1 in edits1_general(word) for e2 in edits1_general(e1))

def known(words):
    return set(w for w in words if w in WORDS)

def candidates(word):
    return (
        known(edits1_custom(word)) or
        known([word]) or
        known(edits1_general(word)) or
        known(edits2(word)) or
        [word]
    )

# Koreksi kata
def correction(word):
    original = word
    lower_word = word.lower()
    result = max(candidates(lower_word), key=P)

    # Jaga kapitalisasi
    if original.istitle():  # Kapital di awal, contoh: Indonesia
        result = result.capitalize()
    elif original.isupper():  # Semua kapital, contoh: INDONESIA
        result = result.upper()
    # else: semua huruf kecil, biarkan saja

    print(f"[DEBUG] {original} -> {result}")
    return result


# Koreksi paragraf dengan logika pintar
def autocorrect_paragraph_smart(paragraph):
    tokens = re.findall(r'\w+|\s+|[^\w\s]', paragraph, re.UNICODE)
    
    corrected = []
    i = 0
    while i < len(tokens):
        token = tokens[i]

        # Jika token hanya 1 huruf
        if re.match(r'\w+', token) and len(token) == 1:
            prev_valid = len(corrected) >= 2 and corrected[-2] in WORDS
            next_valid = (i + 2 < len(tokens)) and tokens[i+2] in WORDS

            # Jika sebelumnya valid, jangan gabung ke belakang
            if not prev_valid and len(corrected) >= 2 and re.match(r'\w+', corrected[-2]):
                combined = corrected[-2] + corrected[-1] + token
                corrected_combined = correction(combined)
                if corrected_combined in WORDS:
                    print(f"[DEBUG] {corrected[-2]} + {token} -> {corrected_combined}")
                    corrected = corrected[:-2]
                    corrected.append(corrected_combined)
                    i += 1
                    continue

            # Jika sesudahnya tidak valid, baru coba gabung ke depan
            if not next_valid and i + 2 < len(tokens) and re.match(r'\w+', tokens[i+2]):
                combined = token + tokens[i+1] + tokens[i+2]
                corrected_combined = correction(combined)
                if corrected_combined in WORDS:
                    print(f"[DEBUG] {token} + {tokens[i+2]} -> {corrected_combined}")
                    corrected.append(corrected_combined)
                    i += 3
                    continue

            corrected.append(token)
            i += 1
            continue

        # Token kata normal
        if re.match(r'\w+', token):
            # Jangan koreksi kalau token berupa angka semua
            if token.isdigit():
                corrected.append(token)
                i += 1
                continue

            # Tambahan untuk kata dua huruf
            if len(token) == 2 and token not in WORDS:
                # Coba gabung ke depan
                if i + 2 < len(tokens) and re.match(r'\w+', tokens[i+2]):
                    combined = token + tokens[i+1] + tokens[i+2]
                    corrected_combined = correction(combined)
                    if corrected_combined in WORDS:
                        print(f"[DEBUG 2huruf] {token} + {tokens[i+2]} -> {corrected_combined}")
                        corrected.append(corrected_combined)
                        i += 3
                        continue

                # Coba gabung ke belakang
                if len(corrected) >= 2 and re.match(r'\w+', corrected[-2]):
                    combined = corrected[-2] + corrected[-1] + token
                    corrected_combined = correction(combined)
                    if corrected_combined in WORDS:
                        print(f"[DEBUG 2huruf] {corrected[-2]} + {token} -> {corrected_combined}")
                        corrected = corrected[:-2]
                        corrected.append(corrected_combined)
                        i += 1
                        continue

            # Koreksi seperti biasa
            corrected_token = correction(token)

            # Coba gabung kalau hasil koreksi tetap tidak dikenali
            if corrected_token == token and token not in WORDS:
                prev_valid = len(corrected) >= 2 and corrected[-2] in WORDS
                next_valid = (i + 2 < len(tokens)) and tokens[i+2] in WORDS

                if not next_valid and i + 2 < len(tokens) and re.match(r'\w+', tokens[i+2]):
                    combined = token + tokens[i+1] + tokens[i+2]
                    corrected_combined = correction(combined)
                    if corrected_combined in WORDS:
                        print(f"[DEBUG] {token} + {tokens[i+2]} -> {corrected_combined}")
                        corrected.append(corrected_combined)
                        i += 3
                        continue

                if not prev_valid and len(corrected) >= 2 and re.match(r'\w+', corrected[-2]):
                    combined = corrected[-2] + corrected[-1] + token
                    corrected_combined = correction(combined)
                    if corrected_combined in WORDS:
                        print(f"[DEBUG] {corrected[-2]} + {token} -> {corrected_combined}")
                        corrected = corrected[:-2]
                        corrected.append(corrected_combined)
                        i += 1
                        continue

            corrected.append(corrected_token)

        else:
            corrected.append(token)

        i += 1

    return ''.join(corrected)


# Contoh penggunaan
paragraf = "indonesa"
print("paragraf typo :", paragraf)
print("paragraf koreksi:", autocorrect_paragraph_smart(paragraf))

