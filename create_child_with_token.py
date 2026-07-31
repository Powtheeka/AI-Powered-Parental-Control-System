import firebase_admin
from firebase_admin import auth, credentials
import requests

# 1️⃣ Initialize Firebase Admin
cred = credentials.Certificate("path/to/serviceAccountKey.json")  # replace with your JSON
firebase_admin.initialize_app(cred)

# 2️⃣ Child account details
child_email = "newchild@example.com"      # test email you control
child_password = "NewChildPassword123!"              # password you choose
child_name = "Test Child"                  # optional display name

# 3️⃣ Create child in Firebase (skip if already exists)
try:
    user = auth.create_user(
        email=child_email,
        password=child_password,
        display_name=child_name
    )
    print(f"Child created successfully: UID={user.uid}")
except auth.EmailAlreadyExistsError:
    print("Email already exists, continuing...")
except Exception as e:
    print("Error creating child:", e)

# 4️⃣ Get Firebase ID token using REST API
api_key = "YOUR_FIREBASE_WEB_API_KEY"  # get this from Firebase project settings

url = f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key={api_key}"
payload = {
    "email": child_email,
    "password": child_password,
    "returnSecureToken": True
}

response = requests.post(url, json=payload)
data = response.json()

if "idToken" in data:
    print("\n✅ Firebase ID Token:")
    print(data["idToken"])
    print("\nUse this token in Swagger Authorize field as:")
    print(f"Bearer {data['idToken']}")
else:
    print("Error getting ID token:", data)
