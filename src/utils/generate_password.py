import random
import string

def generate_password(length):
  """
  * @description: Generates a secure random password with mixed character types.
  * @args:
  *   length (int): Desired length of the generated password
  * @returns: str: Randomly generated password string
  * @note:
  *   Uses string.ascii_letters (a-z, A-Z), string.digits (0-9),
  *   and string.punctuation (!"#$%&'()*+,-./:;<=>?@[\]^_`{|}~)
  """
  return ''.join([
    random.choice(string.ascii_letters + string.digits + string.punctuation )
    for n in range(length)
  ])