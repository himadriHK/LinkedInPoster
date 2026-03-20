import sys
from pathlib import Path
import webbrowser

sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from linkedin_api import LinkedInAuth
authApi=LinkedInAuth("86hm2hvuq3urld","WPL_AP1.M1VQY8Z3H8dm1MfJ.rddcdw==")
auth_url=authApi.get_authorization_url()
print("Authorization URL:", auth_url)
webbrowser.open(auth_url)
callback_url = input("Enter the callback URL after authorization: ")
auth_code = authApi.get_authorization_code_from_url(callback_url)
print("Authorization Code:", auth_code)
access_token = authApi.get_access_token(auth_code)
print("Access Token:", access_token)
print("Person URN:", authApi.get_person_urn(access_token))