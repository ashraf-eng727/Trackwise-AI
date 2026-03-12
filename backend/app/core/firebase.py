"""
Firebase Admin SDK Initialization
Handles Firebase Authentication, Firestore, and Realtime Database
Gracefully falls back to mock mode if credentials are not configured.
"""
import firebase_admin
from firebase_admin import credentials, firestore, db, auth
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)


class MockFirestoreClient:
    """In-memory mock Firestore client for development without credentials"""

    def __init__(self):
        self._store = {}

    def collection(self, name):
        return MockCollection(self._store.setdefault(name, {}))


class MockDocument:
    def __init__(self, store, doc_id):
        self._store = store
        self._id = doc_id

    def set(self, data, merge=False):
        if merge and self._id in self._store:
            self._store[self._id].update(data)
        else:
            self._store[self._id] = dict(data)

    def get(self):
        data = self._store.get(self._id)
        return MockDocumentSnapshot(data)

    def update(self, data):
        if self._id not in self._store:
            self._store[self._id] = {}
        # Support dot-notation keys like "timestamps.picked_up"
        for key, val in data.items():
            parts = key.split(".")
            target = self._store[self._id]
            for part in parts[:-1]:
                target = target.setdefault(part, {})
            target[parts[-1]] = val

    def delete(self):
        self._store.pop(self._id, None)


class MockDocumentSnapshot:
    def __init__(self, data):
        self._data = data
        self.exists = data is not None

    def to_dict(self):
        return dict(self._data) if self._data else {}


class MockQueryResult:
    def __init__(self, docs):
        self._docs = docs

    def __iter__(self):
        for doc_id, data in self._docs.items():
            yield MockDocumentSnapshot(data)

    def stream(self):
        return self


class MockCollection:
    def __init__(self, store):
        self._store = store

    def document(self, doc_id):
        return MockDocument(self._store, doc_id)

    def where(self, field, op, value):
        filtered = {
            k: v for k, v in self._store.items()
            if v.get(field) == value
        }
        return MockQueryResult(filtered)

    def stream(self):
        for doc_id, data in self._store.items():
            yield MockDocumentSnapshot(data)

    def add(self, data):
        import uuid
        doc_id = str(uuid.uuid4())
        self._store[doc_id] = data
        return None, MockDocument(self._store, doc_id)


class FirebaseService:
    """Firebase service singleton"""

    _instance = None
    _initialized = False

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if not self._initialized:
            self.initialize()
            FirebaseService._initialized = True

    def initialize(self):
        """Initialize Firebase Admin SDK, or fall back to mock mode"""
        try:
            cred_path = settings.get_firebase_credentials_path()

            # Always log the resolved path so the user can confirm it's correct
            logger.info(f"🔑 Firebase credentials path: {cred_path}")
            logger.info(f"   File exists: {cred_path.exists()}")

            if not cred_path.exists():
                logger.warning(
                    f"Firebase credentials NOT found at {cred_path}. "
                    "Running in MOCK mode — data is in-memory only and will NOT persist."
                )
                self._mock_mode = True
                self.firestore_client = MockFirestoreClient()
                self.realtime_db_client = None
                return

            cred = credentials.Certificate(str(cred_path))
            firebase_admin.initialize_app(cred, {
                'databaseURL': settings.firebase_database_url,
                'projectId': settings.firebase_project_id
            })

            self.firestore_client = firestore.client()
            self.realtime_db_client = db.reference()
            self._mock_mode = False
            logger.info("Firebase Admin SDK initialized successfully")

        except Exception as e:
            logger.warning(
                f"Firebase initialization failed ({e}). "
                "Falling back to in-memory MOCK mode."
            )
            self._mock_mode = True
            self.firestore_client = MockFirestoreClient()
            self.realtime_db_client = None

    def get_firestore(self):
        """Get Firestore client (real or mock)"""
        return self.firestore_client

    def get_realtime_db(self):
        """Get Realtime Database reference"""
        return self.realtime_db_client

    def is_mock(self):
        return getattr(self, '_mock_mode', True)

    def verify_token(self, id_token: str):
        """Verify Firebase ID token"""
        if self._mock_mode:
            if not id_token or id_token == "invalid":
                return None
            try:
                # In mock mode, decode the real Firebase token without signature verification to get the authentic UID
                from jose import jwt
                decoded = jwt.decode(id_token, options={"verify_signature": False})
                uid = decoded.get('user_id') or decoded.get('uid') or "mock_user_001"
                email = decoded.get('email', "dev@example.com")
                return {"uid": uid, "email": email, "role": "customer"}
            except Exception:
                return {"uid": "mock_user_001", "email": "dev@example.com", "role": "customer"}
        try:
            decoded_token = auth.verify_id_token(id_token, clock_skew_seconds=10)
            return decoded_token
        except Exception as e:
            logger.error(f"Token verification failed: {str(e)}")
            return None

    def get_user(self, uid: str):
        """Get user by UID"""
        if self._mock_mode:
            return {"uid": uid, "email": "dev@example.com"}
        try:
            user = auth.get_user(uid)
            return user
        except Exception as e:
            logger.error(f"Failed to get user {uid}: {str(e)}")
            return None

    def create_user(self, email: str, password: str):
        """Create a new user"""
        if self._mock_mode:
            import uuid
            return {"uid": str(uuid.uuid4()), "email": email}
        try:
            user = auth.create_user(email=email, password=password)
            return user
        except Exception as e:
            logger.error(f"Failed to create user: {str(e)}")
            raise

    def delete_user(self, uid: str):
        """Delete a user"""
        if self._mock_mode:
            logger.info(f"Mock: skipping delete for user {uid}")
            return
        try:
            auth.delete_user(uid)
            logger.info(f"User {uid} deleted successfully")
        except Exception as e:
            logger.error(f"Failed to delete user {uid}: {str(e)}")
            raise


# Global Firebase service instance
firebase_service = FirebaseService()


def get_firestore():
    """Dependency to get Firestore client"""
    return firebase_service.get_firestore()


def get_realtime_db():
    """Dependency to get Realtime Database reference"""
    return firebase_service.get_realtime_db()
