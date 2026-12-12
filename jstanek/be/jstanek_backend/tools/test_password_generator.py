import random
import string
import unittest

from . import passsword_generator


class TestPasswordGenerator(unittest.TestCase):

    def setUp(self):
        random.seed(0)  # [AI ASSISTED CODE] deterministic for tests


    def test_lowercase_password(self):
        psw_opt = passsword_generator.PasswordOptions(
            length=10,
            lowercase=True,
            uppercase=False,
            numeric=False,
            special=False,
        )
        psw = passsword_generator.generate_password(psw_opt)
        self.assertEqual(len(psw), 10)
        self.check_for_letter_in_password(psw, string.ascii_lowercase)

    def test_uppercase_password(self):
        psw_opt = passsword_generator.PasswordOptions(
            length=10,
            lowercase=False,
            uppercase=True,
            numeric=False,
            special=False,
        )
        psw = passsword_generator.generate_password(psw_opt)
        self.assertEqual(len(psw), 10)
        self.check_for_letter_in_password(psw, string.ascii_uppercase)

    def test_numeric_password(self):
        psw_opt = passsword_generator.PasswordOptions(
            length=10,
            lowercase=False,
            uppercase=False,
            numeric=True,
            special=False,
        )
        psw = passsword_generator.generate_password(psw_opt)
        self.assertEqual(len(psw), 10)
        self.check_for_letter_in_password(psw, string.digits)

    def test_special_password(self):
        psw_opt = passsword_generator.PasswordOptions(
            length=10,
            lowercase=False,
            uppercase=False,
            numeric=False,
            special=True,
        )
        psw = passsword_generator.generate_password(psw_opt)
        self.assertEqual(len(psw), 10)
        self.check_for_letter_in_password(psw, string.punctuation)

    def check_for_letter_in_password(self, psw, set_of_letters):
        for letter in set_of_letters:
            if letter in psw:
                break
        else:
            self.fail(f"Password does not contain any letters from set ({set_of_letters})")

    def test_generate_password(self):
        psw_opt = passsword_generator.PasswordOptions()
        psw_opt.length = 10
        psw_opt.lowercase = True
        psw_opt.uppercase = True
        psw_opt.numeric = True
        psw_opt.special = True
        psw = passsword_generator.generate_password(psw_opt)
        self.assertEqual(len(psw), 10)
        self.check_for_letter_in_password(psw, string.ascii_lowercase)
        self.check_for_letter_in_password(psw, string.ascii_uppercase)
        self.check_for_letter_in_password(psw, string.digits)
        self.check_for_letter_in_password(psw, string.punctuation)

    def test_password_length_zero_raises(self):
        psw_opt = passsword_generator.PasswordOptions(length=0)
        self.assertRaises(ValueError, passsword_generator.generate_password, psw_opt)

    def test_password_no_class_raises(self):
        psw_opt = passsword_generator.PasswordOptions(
            length=8, lowercase=False, uppercase=False, numeric=False, special=False
        )
        self.assertRaises(ValueError, passsword_generator.generate_password, psw_opt)

    def test_password_charset_membership(self):
        # ensure generated chars are only from allowed sets
        psw_opt = passsword_generator.PasswordOptions(
            length=20, lowercase=True, uppercase=True, numeric=False, special=False
        )
        psw = passsword_generator.generate_password(psw_opt)
        allowed = set(string.ascii_lowercase + string.ascii_uppercase)
        self.assertTrue(set(psw).issubset(allowed))

