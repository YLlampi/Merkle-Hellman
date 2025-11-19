from flask import Flask, render_template, request, jsonify
import random
import math

app = Flask(__name__)


def generate_mh_keys(n=8):
    """Genera claves para bloques de 8 bits (1 byte)"""
    w = []
    current_sum = 0
    for _ in range(n):
        val = current_sum + random.randint(1, 10)
        w.append(val)
        current_sum += val
    
    q = current_sum + random.randint(1, 100)
    
    while True:
        r = random.randint(2, q - 1)
        if math.gcd(r, q) == 1:
            break
            
    beta = [(val * r) % q for val in w]
    
    return {
        "public_key": beta,
        "private_key": {"w": w, "q": q, "r": r}
    }

def mod_inverse(a, m):
    return pow(a, -1, m)

def solve_knapsack(target, w):
    """Algoritmo Voraz para mochila supercreciente"""
    bits = []
    for val in reversed(w):
        if val <= target:
            bits.insert(0, '1')
            target -= val
        else:
            bits.insert(0, '0')
    return "".join(bits)


@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/generate', methods=['POST'])
def generate():
    keys = generate_mh_keys(n=8)
    return jsonify(keys)

@app.route('/api/encrypt', methods=['POST'])
def encrypt():
    data = request.json
    message = data.get('message', '')
    public_key = data.get('public_key', [])

    if not message or len(public_key) != 8:
        return jsonify({"error": "Datos inválidos"}), 400

    cipher_ints = []
    details = []

    for char in message:
        bits = format(ord(char), '08b')
        
        c_val = 0
        for i, bit in enumerate(bits):
            if bit == '1':
                c_val += public_key[i]
        
        cipher_ints.append(c_val)
        details.append(f"'{char}' ({bits}) -> Cifrado: {c_val}")

    return jsonify({
        "ciphertext": cipher_ints,
        "logs": details
    })

@app.route('/api/decrypt', methods=['POST'])
def decrypt():
    data = request.json
    ciphertext = data.get('ciphertext', [])
    priv = data.get('private_key', {})

    w = priv.get('w')
    q = priv.get('q')
    r = priv.get('r')

    decrypted_msg = ""
    details = []

    try:
        r_inv = mod_inverse(r, q)
    except:
        return jsonify({"error": "Error en claves"}), 400

    for c in ciphertext:
        c_prime = (c * r_inv) % q
        
        bits = solve_knapsack(c_prime, w)
        
        char = chr(int(bits, 2))
        decrypted_msg += char
        details.append(f"C={c} -> C'={c_prime} -> Bits={bits} -> '{char}'")

    return jsonify({
        "decrypted_message": decrypted_msg,
        "logs": details
    })

if __name__ == '__main__':
    app.run(debug=True)