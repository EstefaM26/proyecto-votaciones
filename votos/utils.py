import random
import string
import re

def validar_contrasena(password):
    if len(password) < 8:
        return False
    if not re.search(r'[A-Z]', password):
        return False
    if not re.search(r'[a-z]', password):
        return False
    if not re.search(r'[0-9]', password):
        return False
    # Si quieres validar símbolos, descomenta esta línea
    # if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
    #     return False
    return True

def generar_password():
    caracteres = string.ascii_letters + string.digits  # agrega símbolos si quieres
    while True:
        password = ''.join(random.choices(caracteres, k=8))
        if validar_contrasena(password):
            return password
